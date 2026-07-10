import pytest

from src.infrastructure.db.extensions import db
from src.infrastructure.db.models import CollectionPoint, Item, User
from src.presentation.web.app import create_app


@pytest.fixture
def app():
    app = create_app(
        test_config={
            "TESTING": True,
            "WTF_CSRF_ENABLED": False,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "AUTO_SEED": False,
        }
    )

    with app.app_context():
        db.create_all()

        admin = User(name="Admin Teste", email="admin@test.com", role="admin")
        admin.set_password("123456")
        user = User(name="Usuario Teste", email="user@test.com", role="user")
        user.set_password("123456")

        db.session.add_all(
            [
                admin,
                user,
                Item(name="Celular", points=50),
                CollectionPoint(
                    name="Eco Ponto Teste",
                    address="Rua Teste, 10",
                    latitude=-23.5505,
                    longitude=-46.6333,
                ),
            ]
        )
        db.session.commit()

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, email: str, password: str):
    return client.post(
        "/auth/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )
