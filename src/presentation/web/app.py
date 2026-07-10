import click
from flask import Flask, redirect, render_template, url_for
from flask_login import current_user

from src.infrastructure.config.settings import get_config
from src.infrastructure.db.extensions import csrf, db, login_manager, migrate
from src.infrastructure.db.models import CollectionPoint, Company, Item, Reward, User
from src.presentation.web.routes.admin_routes import admin_bp
from src.presentation.web.routes.auth_routes import auth_bp
from src.presentation.web.routes.company_routes import company_bp
from src.presentation.web.routes.user_routes import user_bp


def create_app(config_name: str | None = None, test_config: dict | None = None):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(get_config(config_name))
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(admin_bp)

    @app.cli.command("ecotech-seed")
    def seed_command():
        """Popula dados iniciais da aplicacao."""
        _seed_initial_data()
        click.echo("Dados iniciais aplicados com sucesso.")

    @app.route("/")
    def index():
        if not current_user.is_authenticated:
            return redirect(url_for("auth.login"))
        if current_user.role == "admin":
            return redirect(url_for("admin.dashboard"))
        if current_user.role == "company":
            return redirect(url_for("company.dashboard"))
        return redirect(url_for("user.dashboard"))

    @app.route("/health")
    def healthcheck():
        return {"status": "ok"}

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("shared/forbidden.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("shared/not_found.html"), 404

    with app.app_context():
        if app.config.get("AUTO_SEED", False):
            _seed_initial_data()

    return app


def _seed_initial_data():
    if not User.query.filter_by(email="admin@ecotech.local").first():
        admin = User(name="Administrador", email="admin@ecotech.local", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)

    if Item.query.count() == 0:
        db.session.add_all(
            [
                Item(name="Celular", points=50, environmental_impact=1.8),
                Item(name="Notebook", points=120, environmental_impact=3.2),
                Item(name="Bateria", points=30, environmental_impact=0.9),
            ]
        )

    if CollectionPoint.query.count() == 0:
        db.session.add_all(
            [
                CollectionPoint(
                    name="Eco Ponto Centro",
                    address="Praça Central, 100",
                    latitude=-23.5505,
                    longitude=-46.6333,
                ),
                CollectionPoint(
                    name="Eco Ponto Zona Norte",
                    address="Av. Norte, 250",
                    latitude=-23.5000,
                    longitude=-46.6200,
                ),
            ]
        )

    if Company.query.count() == 0:
        company = Company(
            name="Eco Vantagens",
            description="Parceira de recompensas sustentáveis.",
            website="https://ecovantagens.local",
            contact="contato@ecovantagens.local",
        )
        db.session.add(company)
        db.session.flush()

        db.session.add_all(
            [
                Reward(
                    company_id=company.id,
                    name="Cupom 10% OFF",
                    description="Desconto em compras selecionadas.",
                    reward_type="coupon",
                    points_cost=100,
                    coupon_code="ECO10",
                ),
                Reward(
                    company_id=company.id,
                    name="Caneca sustentável",
                    description="Produto promocional da empresa parceira.",
                    reward_type="product",
                    points_cost=180,
                ),
            ]
        )

    default_company = Company.query.order_by(Company.id.asc()).first()
    if (
        default_company
        and not User.query.filter_by(email="empresa@ecotech.local").first()
    ):
        company_user = User(
            name="Conta Empresa",
            email="empresa@ecotech.local",
            role="company",
            company_id=default_company.id,
        )
        company_user.set_password("empresa123")
        db.session.add(company_user)

    db.session.commit()
