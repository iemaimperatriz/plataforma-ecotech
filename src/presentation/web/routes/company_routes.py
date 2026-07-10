from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from src.infrastructure.auth.decorators import role_required
from src.infrastructure.db.extensions import db
from src.infrastructure.db.models import Company, Redemption, Reward, User


company_bp = Blueprint("company", __name__, url_prefix="/company")


@company_bp.route("/dashboard", methods=["GET"])
@login_required
@role_required("company")
def dashboard():
    if not current_user.company_id:
        flash("Conta de empresa sem vínculo. Fale com o administrador.", "warning")
        return render_template(
            "dashboard/company_dashboard.html",
            company=None,
            requested_redemptions=[],
            delivered_redemptions=[],
            stats={"requested": 0, "delivered": 0, "total": 0},
            q="",
        )

    company = Company.query.get(current_user.company_id)
    if not company:
        flash("Empresa vinculada não encontrada.", "warning")
        return redirect(url_for("auth.logout"))

    q = (request.args.get("q") or "").strip()
    base_query = (
        Redemption.query.join(Reward).join(User)
        .filter(Reward.company_id == company.id)
    )
    if q:
        base_query = base_query.filter(
            User.name.ilike(f"%{q}%")
            | User.email.ilike(f"%{q}%")
            | Reward.name.ilike(f"%{q}%")
        )

    requested_redemptions = (
        base_query.filter(Redemption.status == "requested")
        .order_by(Redemption.created_at.asc())
        .all()
    )
    delivered_redemptions = (
        base_query.filter(Redemption.status == "delivered")
        .order_by(Redemption.updated_at.desc())
        .all()
    )

    stats = {
        "requested": len(requested_redemptions),
        "delivered": len(delivered_redemptions),
        "total": len(requested_redemptions) + len(delivered_redemptions),
    }
    return render_template(
        "dashboard/company_dashboard.html",
        company=company,
        requested_redemptions=requested_redemptions,
        delivered_redemptions=delivered_redemptions,
        stats=stats,
        q=q,
    )


@company_bp.route("/redemptions/<int:redemption_id>/deliver", methods=["POST"])
@login_required
@role_required("company")
def deliver_redemption(redemption_id: int):
    if not current_user.company_id:
        flash("Conta de empresa sem vínculo. Fale com o administrador.", "warning")
        return redirect(url_for("company.dashboard"))

    redemption = (
        Redemption.query.join(Reward)
        .filter(
            Redemption.id == redemption_id,
            Reward.company_id == current_user.company_id,
        )
        .first_or_404()
    )

    if redemption.status != "requested":
        flash("Este resgate já foi processado.", "info")
        return redirect(url_for("company.dashboard"))

    redemption.status = "delivered"
    db.session.commit()
    flash("Resgate marcado como entregue com sucesso.", "success")
    return redirect(url_for("company.dashboard"))
