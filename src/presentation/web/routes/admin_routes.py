from pathlib import Path
from uuid import uuid4

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func
from werkzeug.utils import secure_filename

from src.infrastructure.auth.decorators import role_required
from src.infrastructure.db.extensions import db
from src.infrastructure.db.models import (
    CollectionPoint,
    Company,
    Disposal,
    Item,
    Redemption,
    Reward,
    User,
)
from src.presentation.web.forms import (
    CollectionPointForm,
    CompanyForm,
    ItemForm,
    RewardForm,
    UserCreateForm,
    UserUpdateForm,
)


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

_ITEM_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def _save_item_image(uploaded_file) -> str | None:
    if not uploaded_file or not uploaded_file.filename:
        return None

    original_name = secure_filename(uploaded_file.filename)
    suffix = Path(original_name).suffix.lower()
    if suffix not in _ITEM_IMAGE_EXTENSIONS:
        return None

    relative_dir = Path("uploads") / "items"
    absolute_dir = Path(current_app.static_folder) / relative_dir
    absolute_dir.mkdir(parents=True, exist_ok=True)

    generated_name = f"item-{uuid4().hex}{suffix}"
    destination = absolute_dir / generated_name
    uploaded_file.save(destination)
    return str(relative_dir / generated_name).replace("\\", "/")


def _delete_item_image(image_path: str | None) -> None:
    if not image_path:
        return
    target = Path(current_app.static_folder) / image_path
    if target.exists() and target.is_file():
        target.unlink()


def _company_choices(include_inactive: bool = True):
    query = Company.query
    if not include_inactive:
        query = query.filter_by(is_active=True)
    companies = query.order_by(Company.name.asc()).all()
    return [(0, "Sem empresa vinculada")] + [(company.id, company.name) for company in companies]


@admin_bp.route("/dashboard")
@login_required
@role_required("admin")
def dashboard():
    stats = {
        "users": User.query.count(),
        "items": Item.query.count(),
        "points": CollectionPoint.query.count(),
        "companies": Company.query.count(),
        "rewards": Reward.query.count(),
        "redemptions": Redemption.query.count(),
        "delivered_redemptions": Redemption.query.filter(
            Redemption.status.in_(["delivered", "completed"])
        ).count(),
        "disposals": Disposal.query.count(),
    }
    return render_template("dashboard/admin_dashboard.html", stats=stats)


@admin_bp.route("/redemptions", methods=["GET"])
@login_required
@role_required("admin")
def redemptions():
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("status") or "all").strip()
    query = (
        Redemption.query
        .join(Reward, Redemption.reward_id == Reward.id)
        .join(User, Redemption.user_id == User.id)
        .join(Company, Reward.company_id == Company.id)
    )

    if q:
        query = query.filter(
            User.name.ilike(f"%{q}%")
            | User.email.ilike(f"%{q}%")
            | Reward.name.ilike(f"%{q}%")
            | Company.name.ilike(f"%{q}%")
        )
    if status == "requested":
        query = query.filter(Redemption.status == "requested")
    elif status == "delivered":
        query = query.filter(Redemption.status.in_(["delivered", "completed"]))

    page = request.args.get("page", 1, type=int)
    pagination = query.order_by(Redemption.updated_at.desc()).paginate(
        page=page,
        per_page=10,
        error_out=False,
    )
    return render_template(
        "dashboard/admin_redemptions.html",
        redemptions=pagination.items,
        pagination=pagination,
        q=q,
        status=status,
    )


@admin_bp.route("/items", methods=["GET"])
@login_required
@role_required("admin")
def items():
    q = (request.args.get("q") or "").strip()
    page = request.args.get("page", 1, type=int)
    query = Item.query
    if q:
        query = query.filter(Item.name.ilike(f"%{q}%"))

    pagination = query.order_by(Item.created_at.desc()).paginate(
        page=page,
        per_page=10,
        error_out=False,
    )
    return render_template(
        "dashboard/admin_items.html",
        items=pagination.items,
        pagination=pagination,
        q=q,
    )


@admin_bp.route("/items/new", methods=["GET", "POST"])
@login_required
@role_required("admin")
def create_item():
    form = ItemForm()
    if form.validate_on_submit():
        existing_item = Item.query.filter_by(name=form.name.data.strip()).first()
        if existing_item:
            flash("Já existe um item com este nome.", "warning")
            return redirect(url_for("admin.create_item"))

        environmental_impact = form.environmental_impact.data
        if environmental_impact is None:
            environmental_impact = round(form.points.data * 0.12, 2)

        item = Item(
            name=form.name.data.strip(),
            points=form.points.data,
            environmental_impact=environmental_impact,
            image_path=_save_item_image(form.image.data),
            is_active=form.is_active.data,
        )
        db.session.add(item)
        db.session.commit()
        flash("Item cadastrado com sucesso.", "success")
        return redirect(url_for("admin.items"))

    return render_template("dashboard/admin_item_create.html", form=form)


@admin_bp.route("/items/<int:item_id>/toggle", methods=["POST"])
@login_required
@role_required("admin")
def toggle_item(item_id: int):
    item = Item.query.get_or_404(item_id)
    item.is_active = not item.is_active
    db.session.commit()
    flash("Status do item atualizado.", "info")
    return redirect(url_for("admin.items"))


@admin_bp.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_item(item_id: int):
    item = Item.query.get_or_404(item_id)
    form = ItemForm(obj=item)
    if form.validate_on_submit():
        existing_item = Item.query.filter_by(name=form.name.data.strip()).first()
        if existing_item and existing_item.id != item.id:
            flash("Já existe outro item com este nome.", "warning")
            return render_template("dashboard/admin_item_edit.html", form=form, item=item)

        item.name = form.name.data.strip()
        item.points = form.points.data
        item.environmental_impact = (
            form.environmental_impact.data
            if form.environmental_impact.data is not None
            else round(form.points.data * 0.12, 2)
        )
        new_image_path = _save_item_image(form.image.data)
        if new_image_path:
            _delete_item_image(item.image_path)
            item.image_path = new_image_path
        item.is_active = form.is_active.data
        db.session.commit()
        flash("Item atualizado com sucesso.", "success")
        return redirect(url_for("admin.items"))

    return render_template("dashboard/admin_item_edit.html", form=form, item=item)


@admin_bp.route("/items/<int:item_id>/delete", methods=["POST"])
@login_required
@role_required("admin")
def delete_item(item_id: int):
    item = Item.query.get_or_404(item_id)
    if item.disposals:
        flash("Item com descarte associado não pode ser removido. Desative o item.", "warning")
        return redirect(url_for("admin.items"))

    _delete_item_image(item.image_path)
    db.session.delete(item)
    db.session.commit()
    flash("Item removido com sucesso.", "success")
    return redirect(url_for("admin.items"))


@admin_bp.route("/collection-points", methods=["GET"])
@login_required
@role_required("admin")
def collection_points():
    q = (request.args.get("q") or "").strip()
    page = request.args.get("page", 1, type=int)
    query = CollectionPoint.query
    if q:
        query = query.filter(
            CollectionPoint.name.ilike(f"%{q}%")
            | CollectionPoint.address.ilike(f"%{q}%")
        )

    pagination = query.order_by(CollectionPoint.created_at.desc()).paginate(
        page=page,
        per_page=10,
        error_out=False,
    )
    return render_template(
        "dashboard/admin_collection_points.html",
        points=pagination.items,
        pagination=pagination,
        q=q,
    )


@admin_bp.route("/collection-points/new", methods=["GET", "POST"])
@login_required
@role_required("admin")
def create_collection_point():
    form = CollectionPointForm()
    if form.validate_on_submit():
        point = CollectionPoint(
            name=form.name.data.strip(),
            address=form.address.data.strip(),
            latitude=form.latitude.data,
            longitude=form.longitude.data,
            is_active=form.is_active.data,
        )
        db.session.add(point)
        db.session.commit()
        flash("Ponto de descarte cadastrado com sucesso.", "success")
        return redirect(url_for("admin.collection_points"))

    return render_template("dashboard/admin_collection_point_create.html", form=form)


@admin_bp.route("/collection-points/<int:point_id>/toggle", methods=["POST"])
@login_required
@role_required("admin")
def toggle_collection_point(point_id: int):
    point = CollectionPoint.query.get_or_404(point_id)
    point.is_active = not point.is_active
    db.session.commit()
    flash("Status do ponto atualizado.", "info")
    return redirect(url_for("admin.collection_points"))


@admin_bp.route("/collection-points/<int:point_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_collection_point(point_id: int):
    point = CollectionPoint.query.get_or_404(point_id)
    form = CollectionPointForm(obj=point)

    if form.validate_on_submit():
        point.name = form.name.data.strip()
        point.address = form.address.data.strip()
        point.latitude = form.latitude.data
        point.longitude = form.longitude.data
        point.is_active = form.is_active.data
        db.session.commit()
        flash("Ponto de descarte atualizado com sucesso.", "success")
        return redirect(url_for("admin.collection_points"))

    return render_template(
        "dashboard/admin_collection_point_edit.html",
        form=form,
        point=point,
    )


@admin_bp.route("/collection-points/<int:point_id>/delete", methods=["POST"])
@login_required
@role_required("admin")
def delete_collection_point(point_id: int):
    point = CollectionPoint.query.get_or_404(point_id)
    if point.disposals:
        flash(
            "Ponto com descarte associado não pode ser removido. Desative o ponto.",
            "warning",
        )
        return redirect(url_for("admin.collection_points"))

    db.session.delete(point)
    db.session.commit()
    flash("Ponto de descarte removido com sucesso.", "success")
    return redirect(url_for("admin.collection_points"))


@admin_bp.route("/companies", methods=["GET"])
@login_required
@role_required("admin")
def companies():
    q = (request.args.get("q") or "").strip()
    page = request.args.get("page", 1, type=int)
    query = Company.query
    if q:
        query = query.filter(Company.name.ilike(f"%{q}%"))

    pagination = query.order_by(Company.created_at.desc()).paginate(
        page=page,
        per_page=10,
        error_out=False,
    )
    return render_template(
        "dashboard/admin_companies.html",
        companies=pagination.items,
        pagination=pagination,
        q=q,
    )


@admin_bp.route("/companies/new", methods=["GET", "POST"])
@login_required
@role_required("admin")
def create_company():
    form = CompanyForm()
    if form.validate_on_submit():
        existing_company = Company.query.filter_by(name=form.name.data.strip()).first()
        if existing_company:
            flash("Já existe uma empresa com este nome.", "warning")
            return redirect(url_for("admin.create_company"))

        company = Company(
            name=form.name.data.strip(),
            description=(form.description.data or "").strip() or None,
            website=(form.website.data or "").strip() or None,
            contact=(form.contact.data or "").strip() or None,
            is_active=form.is_active.data,
        )
        db.session.add(company)
        db.session.commit()
        flash("Empresa cadastrada com sucesso.", "success")
        return redirect(url_for("admin.companies"))

    return render_template("dashboard/admin_company_create.html", form=form)


@admin_bp.route("/companies/<int:company_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_company(company_id: int):
    company = Company.query.get_or_404(company_id)
    form = CompanyForm(obj=company)
    if form.validate_on_submit():
        existing_company = Company.query.filter_by(name=form.name.data.strip()).first()
        if existing_company and existing_company.id != company.id:
            flash("Já existe outra empresa com este nome.", "warning")
            return render_template("dashboard/admin_company_edit.html", form=form, company=company)

        company.name = form.name.data.strip()
        company.description = (form.description.data or "").strip() or None
        company.website = (form.website.data or "").strip() or None
        company.contact = (form.contact.data or "").strip() or None
        company.is_active = form.is_active.data
        db.session.commit()
        flash("Empresa atualizada com sucesso.", "success")
        return redirect(url_for("admin.companies"))

    return render_template("dashboard/admin_company_edit.html", form=form, company=company)


@admin_bp.route("/companies/<int:company_id>/toggle", methods=["POST"])
@login_required
@role_required("admin")
def toggle_company(company_id: int):
    company = Company.query.get_or_404(company_id)
    company.is_active = not company.is_active
    db.session.commit()
    flash("Status da empresa atualizado.", "info")
    return redirect(url_for("admin.companies"))


@admin_bp.route("/companies/<int:company_id>/delete", methods=["POST"])
@login_required
@role_required("admin")
def delete_company(company_id: int):
    company = Company.query.get_or_404(company_id)
    if company.rewards:
        flash("Empresa com recompensas vinculadas não pode ser removida.", "warning")
        return redirect(url_for("admin.companies"))

    db.session.delete(company)
    db.session.commit()
    flash("Empresa removida com sucesso.", "success")
    return redirect(url_for("admin.companies"))


@admin_bp.route("/rewards", methods=["GET"])
@login_required
@role_required("admin")
def rewards():
    q = (request.args.get("q") or "").strip()
    page = request.args.get("page", 1, type=int)
    query = Reward.query.join(Company)
    if q:
        query = query.filter(Reward.name.ilike(f"%{q}%") | Company.name.ilike(f"%{q}%"))

    pagination = query.order_by(Reward.created_at.desc()).paginate(
        page=page,
        per_page=10,
        error_out=False,
    )
    return render_template(
        "dashboard/admin_rewards.html",
        rewards=pagination.items,
        pagination=pagination,
        q=q,
    )


@admin_bp.route("/rewards/new", methods=["GET", "POST"])
@login_required
@role_required("admin")
def create_reward():
    form = RewardForm()
    companies = Company.query.filter_by(is_active=True).order_by(Company.name.asc()).all()
    form.company_id.choices = [(company.id, company.name) for company in companies]

    if form.validate_on_submit():
        existing_reward = Reward.query.filter_by(
            company_id=form.company_id.data,
            name=form.name.data.strip(),
        ).first()
        if existing_reward:
            flash("Já existe uma recompensa com este nome para essa empresa.", "warning")
            return redirect(url_for("admin.create_reward"))

        reward_type = form.reward_type.data
        coupon_code = (form.coupon_code.data or "").strip() or None
        if reward_type == "coupon" and not coupon_code:
            coupon_code = f"ECOTECH-{form.name.data.strip().upper().replace(' ', '-')}-{form.points_cost.data}"

        reward = Reward(
            company_id=form.company_id.data,
            name=form.name.data.strip(),
            description=(form.description.data or "").strip() or None,
            reward_type=reward_type,
            points_cost=form.points_cost.data,
            coupon_code=coupon_code,
            is_active=form.is_active.data,
        )
        db.session.add(reward)
        db.session.commit()
        flash("Recompensa cadastrada com sucesso.", "success")
        return redirect(url_for("admin.rewards"))

    if not form.company_id.choices:
        flash("Cadastre ao menos uma empresa ativa antes de criar recompensas.", "warning")
    return render_template("dashboard/admin_reward_create.html", form=form)


@admin_bp.route("/rewards/<int:reward_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_reward(reward_id: int):
    reward = Reward.query.get_or_404(reward_id)
    form = RewardForm(obj=reward)
    companies = Company.query.order_by(Company.name.asc()).all()
    form.company_id.choices = [(company.id, company.name) for company in companies]

    if form.validate_on_submit():
        existing_reward = Reward.query.filter_by(
            company_id=form.company_id.data,
            name=form.name.data.strip(),
        ).first()
        if existing_reward and existing_reward.id != reward.id:
            flash("Já existe outra recompensa com este nome para essa empresa.", "warning")
            return render_template("dashboard/admin_reward_edit.html", form=form, reward=reward)

        reward.company_id = form.company_id.data
        reward.name = form.name.data.strip()
        reward.description = (form.description.data or "").strip() or None
        reward.reward_type = form.reward_type.data
        reward.points_cost = form.points_cost.data
        reward.coupon_code = (form.coupon_code.data or "").strip() or None
        reward.is_active = form.is_active.data
        db.session.commit()
        flash("Recompensa atualizada com sucesso.", "success")
        return redirect(url_for("admin.rewards"))

    return render_template("dashboard/admin_reward_edit.html", form=form, reward=reward)


@admin_bp.route("/rewards/<int:reward_id>/toggle", methods=["POST"])
@login_required
@role_required("admin")
def toggle_reward(reward_id: int):
    reward = Reward.query.get_or_404(reward_id)
    reward.is_active = not reward.is_active
    db.session.commit()
    flash("Status da recompensa atualizado.", "info")
    return redirect(url_for("admin.rewards"))


@admin_bp.route("/rewards/<int:reward_id>/delete", methods=["POST"])
@login_required
@role_required("admin")
def delete_reward(reward_id: int):
    reward = Reward.query.get_or_404(reward_id)
    if reward.redemptions:
        flash("Recompensa com troca registrada não pode ser removida.", "warning")
        return redirect(url_for("admin.rewards"))

    db.session.delete(reward)
    db.session.commit()
    flash("Recompensa removida com sucesso.", "success")
    return redirect(url_for("admin.rewards"))


@admin_bp.route("/users", methods=["GET"])
@login_required
@role_required("admin")
def users():
    q = (request.args.get("q") or "").strip()
    page = request.args.get("page", 1, type=int)
    query = User.query
    if q:
        query = query.filter(User.name.ilike(f"%{q}%") | User.email.ilike(f"%{q}%"))

    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page,
        per_page=10,
        error_out=False,
    )
    return render_template(
        "dashboard/admin_users.html",
        users=pagination.items,
        pagination=pagination,
        q=q,
    )


@admin_bp.route("/users/<int:user_id>", methods=["GET"])
@login_required
@role_required("admin")
def user_details(user_id: int):
    user = User.query.get_or_404(user_id)
    if user.role != "user":
        flash("Detalhes completos estão disponíveis apenas para perfis de usuário.", "warning")
        return redirect(url_for("admin.users"))

    q = (request.args.get("q") or "").strip()

    item_rows = (
        db.session.query(
            Item.id,
            Item.name,
            Item.points,
            func.count(Disposal.id).label("disposals_count"),
        )
        .outerjoin(Disposal, (Disposal.item_id == Item.id) & (Disposal.user_id == user.id))
        .group_by(Item.id, Item.name, Item.points)
        .order_by(Item.name.asc())
        .all()
    )

    item_details = [
        {
            "id": row.id,
            "name": row.name,
            "points": row.points,
            "disposals_count": row.disposals_count,
            "total_points": row.disposals_count * row.points,
        }
        for row in item_rows
    ]

    point_query = (
        db.session.query(
            CollectionPoint.id,
            CollectionPoint.name,
            CollectionPoint.address,
            func.count(Disposal.id).label("disposals_count"),
            func.sum(Disposal.points_awarded).label("points_earned"),
        )
        .join(Disposal, Disposal.collection_point_id == CollectionPoint.id)
        .filter(Disposal.user_id == user.id)
        .group_by(CollectionPoint.id, CollectionPoint.name, CollectionPoint.address)
    )

    if q:
        point_query = point_query.filter(
            CollectionPoint.name.ilike(f"%{q}%")
            | CollectionPoint.address.ilike(f"%{q}%")
        )

    point_details = [
        {
            "id": row.id,
            "name": row.name,
            "address": row.address,
            "disposals_count": row.disposals_count,
            "points_earned": row.points_earned or 0,
        }
        for row in point_query.order_by(func.count(Disposal.id).desc(), CollectionPoint.name.asc()).all()
    ]

    summary = {
        "redemptions_count": Redemption.query.filter_by(user_id=user.id).count(),
        "disposals_count": Disposal.query.filter_by(user_id=user.id).count(),
        "points_earned": user.total_points,
        "points_spent": user.redeemed_points,
        "available_points": user.available_points,
    }

    return render_template(
        "dashboard/admin_user_details.html",
        user=user,
        summary=summary,
        item_details=item_details,
        point_details=point_details,
        q=q,
    )


@admin_bp.route("/users/new", methods=["GET", "POST"])
@login_required
@role_required("admin")
def create_user():
    form = UserCreateForm()
    form.company_id.choices = _company_choices(include_inactive=True)
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        if User.query.filter_by(email=email).first():
            flash("Já existe um usuário com este e-mail.", "warning")
            return redirect(url_for("admin.create_user"))

        if form.role.data == "company" and form.company_id.data == 0:
            flash("Selecione uma empresa para contas com perfil Empresa.", "warning")
            return render_template("dashboard/admin_user_create.html", form=form)

        company_id = form.company_id.data or None
        if form.role.data != "company":
            company_id = None

        user = User(
            name=form.name.data.strip(),
            email=email,
            role=form.role.data,
            company_id=company_id,
            is_active_account=form.is_active_account.data,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Usuário cadastrado com sucesso.", "success")
        return redirect(url_for("admin.users"))

    return render_template("dashboard/admin_user_create.html", form=form)


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@login_required
@role_required("admin")
def toggle_user(user_id: int):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("Você não pode desabilitar sua própria conta.", "warning")
        return redirect(url_for("admin.users"))

    user.is_active_account = not user.is_active_account
    db.session.commit()
    flash("Status do usuário atualizado.", "info")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_user(user_id: int):
    user = User.query.get_or_404(user_id)
    form = UserUpdateForm(obj=user)
    form.company_id.choices = _company_choices(include_inactive=True)
    if request.method == "GET":
        form.company_id.data = user.company_id or 0

    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        existing_user = User.query.filter_by(email=email).first()
        if existing_user and existing_user.id != user.id:
            flash("Já existe outro usuário com este e-mail.", "warning")
            return render_template("dashboard/admin_user_edit.html", form=form, user=user)

        if user.id == current_user.id and form.role.data != "admin":
            flash("Você não pode remover seu próprio perfil de administrador.", "warning")
            return render_template("dashboard/admin_user_edit.html", form=form, user=user)

        if form.role.data == "company" and form.company_id.data == 0:
            flash("Selecione uma empresa para contas com perfil Empresa.", "warning")
            return render_template("dashboard/admin_user_edit.html", form=form, user=user)

        user.name = form.name.data.strip()
        user.email = email
        user.role = form.role.data
        user.company_id = form.company_id.data if form.role.data == "company" else None
        user.is_active_account = form.is_active_account.data
        if form.password.data:
            user.set_password(form.password.data)

        db.session.commit()
        flash("Usuário atualizado com sucesso.", "success")
        return redirect(url_for("admin.users"))

    return render_template("dashboard/admin_user_edit.html", form=form, user=user)


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@role_required("admin")
def delete_user(user_id: int):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("Você não pode excluir sua própria conta.", "warning")
        return redirect(url_for("admin.users"))

    if user.disposals:
        flash("Usuário com descarte associado não pode ser excluído.", "warning")
        return redirect(url_for("admin.users"))

    db.session.delete(user)
    db.session.commit()
    flash("Usuário removido com sucesso.", "success")
    return redirect(url_for("admin.users"))
