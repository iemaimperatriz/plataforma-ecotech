from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from src.application.use_cases.collection_points.find_nearby_points import (
    FindNearbyCollectionPointsUseCase,
)
from src.application.use_cases.disposal.register_disposal import RegisterDisposalUseCase
from src.infrastructure.auth.decorators import role_required
from src.infrastructure.db.extensions import db
from src.infrastructure.db.models import CollectionPoint, Disposal, Item, Redemption, Reward
from src.infrastructure.db.repositories.sqlalchemy_collection_point_repository import (
    SQLAlchemyCollectionPointRepository,
)
from src.presentation.web.forms import DisposalForm, UserProfileForm


user_bp = Blueprint("user", __name__, url_prefix="/user")


@user_bp.route("/dashboard")
@login_required
@role_required("user")
def dashboard():
    total_disposals = Disposal.query.filter_by(user_id=current_user.id).count()
    total_points = current_user.total_points

    impact_rows = (
        db.session.query(
            Item.name,
            func.sum(Disposal.quantity).label("total_quantity"),
            func.sum(Disposal.quantity * Item.environmental_impact).label("impact_kg"),
        )
        .join(Disposal, Disposal.item_id == Item.id)
        .filter(Disposal.user_id == current_user.id)
        .group_by(Item.id, Item.name)
        .order_by(func.sum(Disposal.quantity * Item.environmental_impact).desc(), Item.name.asc())
        .all()
    )

    impact_chart = {
        "labels": [row.name for row in impact_rows],
        "quantities": [int(row.total_quantity or 0) for row in impact_rows],
        "impact_kg": [round(float(row.impact_kg or 0), 2) for row in impact_rows],
    }
    total_quantity = sum(impact_chart["quantities"])
    co2_avoided_kg = round(sum(impact_chart["impact_kg"]), 2)

    return render_template(
        "dashboard/user_dashboard.html",
        total_disposals=total_disposals,
        total_points=total_points,
        available_points=current_user.available_points,
        impact_chart=impact_chart,
        impact_total_quantity=total_quantity,
        impact_unique_items=len(impact_chart["labels"]),
        impact_co2_avoided_kg=co2_avoided_kg,
    )


@user_bp.route("/profile", methods=["GET", "POST"])
@login_required
@role_required("user")
def profile():
    form = UserProfileForm(name=current_user.name)
    if form.validate_on_submit():
        current_user.name = form.name.data.strip()
        db.session.commit()
        flash("Dados atualizados com sucesso.", "success")
        return redirect(url_for("user.profile"))
    return render_template("dashboard/user_profile.html", form=form)


@user_bp.route("/rewards", methods=["GET"])
@login_required
@role_required("user")
def rewards():
    active_rewards = (
        Reward.query.join(Reward.company)
        .filter(Reward.is_active.is_(True))
        .order_by(Reward.points_cost.asc(), Reward.created_at.desc())
        .all()
    )
    redemptions = (
        Redemption.query.filter_by(user_id=current_user.id)
        .order_by(Redemption.created_at.desc())
        .all()
    )
    return render_template(
        "dashboard/user_rewards.html",
        rewards=active_rewards,
        redemptions=redemptions,
        available_points=current_user.available_points,
        total_points=current_user.total_points,
    )


@user_bp.route("/rewards/<int:reward_id>/redeem", methods=["POST"])
@login_required
@role_required("user")
def redeem_reward(reward_id: int):
    reward = Reward.query.get_or_404(reward_id)
    if not reward.is_active or not reward.company.is_active:
        flash("Esta recompensa não está mais disponível.", "warning")
        return redirect(url_for("user.rewards"))

    if current_user.available_points < reward.points_cost:
        flash("Você não tem pontos suficientes para esta troca.", "warning")
        return redirect(url_for("user.rewards"))

    redemption = Redemption(
        user_id=current_user.id,
        reward_id=reward.id,
        points_spent=reward.points_cost,
        redemption_code=reward.coupon_code if reward.reward_type == "coupon" else None,
        status="requested",
    )
    db.session.add(redemption)
    db.session.commit()

    flash(
        "Troca realizada com sucesso. Solicitação enviada para a empresa confirmar a entrega do bônus.",
        "success",
    )

    return redirect(url_for("user.rewards"))


@user_bp.route("/disposals/new", methods=["GET", "POST"])
@login_required
@role_required("user")
def new_disposal():
    form = DisposalForm()
    active_items = Item.query.filter_by(is_active=True).order_by(Item.name.asc()).all()
    active_points = (
        CollectionPoint.query.filter_by(is_active=True)
        .order_by(CollectionPoint.name.asc())
        .all()
    )

    form.item_id.choices = [(item.id, f"{item.name} ({item.points} pts)") for item in active_items]
    form.collection_point_id.choices = [(0, "Selecione um ponto de descarte")] + [
        (point.id, point.name) for point in active_points
    ]
    collection_points_data = [
        {
            "id": point.id,
            "name": point.name,
            "address": point.address,
            "latitude": point.latitude,
            "longitude": point.longitude,
        }
        for point in active_points
    ]

    if form.validate_on_submit():
        use_case = RegisterDisposalUseCase()
        disposal = use_case.execute(
            user_id=current_user.id,
            item_id=form.item_id.data,
            collection_point_id=form.collection_point_id.data,
            quantity=form.quantity.data,
            user_latitude=float(form.user_latitude.data)
            if form.user_latitude.data
            else None,
            user_longitude=float(form.user_longitude.data)
            if form.user_longitude.data
            else None,
        )
        flash(
            f"Descarte registrado com sucesso. Você ganhou {disposal.points_awarded} pontos.",
            "success",
        )
        return redirect(url_for("user.dashboard"))

    return render_template(
        "dashboard/user_disposal_form.html",
        form=form,
        collection_points_data=collection_points_data,
    )


@user_bp.route("/collection-points/nearby")
@login_required
@role_required("user")
def nearby_collection_points():
    lat_raw = (request.args.get("lat") or "").strip()
    lng_raw = (request.args.get("lng") or "").strip()
    if not lat_raw or not lng_raw:
        return jsonify([])

    try:
        lat = float(lat_raw)
        lng = float(lng_raw)
    except ValueError:
        return jsonify([])

    if not lat and not lng:
        return jsonify([])

    use_case = FindNearbyCollectionPointsUseCase(SQLAlchemyCollectionPointRepository())
    nearby = use_case.execute(lat, lng, limit=20)
    return jsonify(
        [
            {
                "id": point.id,
                "name": point.name,
                "address": point.address,
                "latitude": point.latitude,
                "longitude": point.longitude,
                "distance_km": point.distance_km,
            }
            for point in nearby
        ]
    )
