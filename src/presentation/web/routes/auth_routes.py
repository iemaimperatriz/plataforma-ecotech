from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required, login_user, logout_user

from src.infrastructure.db.extensions import db
from src.infrastructure.db.models import User
from src.presentation.web.forms import LoginForm, RegisterForm


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return _redirect_by_role()

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if not user or not user.check_password(form.password.data):
            flash("Credenciais inválidas.", "danger")
            return render_template("auth/login.html", form=form)

        if not user.is_active_account:
            flash("Sua conta está desabilitada. Fale com o administrador.", "warning")
            return render_template("auth/login.html", form=form)

        login_user(user)
        return _redirect_by_role()

    return render_template("auth/login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return _redirect_by_role()

    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("Já existe uma conta com este e-mail.", "warning")
            return render_template("auth/register.html", form=form)

        user = User(name=form.name.data.strip(), email=email, role="user")
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash("Conta criada com sucesso. Faça login.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))


def _redirect_by_role():
    if current_user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    if current_user.role == "company":
        return redirect(url_for("company.dashboard"))
    return redirect(url_for("user.dashboard"))
