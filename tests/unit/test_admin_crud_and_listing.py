from src.infrastructure.db.extensions import db
from src.infrastructure.db.models import CollectionPoint, Company, Disposal, Item, Redemption, Reward, User


def login_admin(client):
    return client.post(
        "/auth/login",
        data={"email": "admin@test.com", "password": "123456"},
        follow_redirects=True,
    )


def test_admin_item_crud(client, app):
    login_admin(client)

    response = client.post(
        "/admin/items/new",
        data={"name": "Teclado", "points": 40, "is_active": "y"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Item cadastrado com sucesso" in response.data

    with app.app_context():
        item = Item.query.filter_by(name="Teclado").first()
        assert item is not None
        item_id = item.id

    response = client.post(
        f"/admin/items/{item_id}/edit",
        data={"name": "Teclado Mecanico", "points": 60, "is_active": "y"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Item atualizado com sucesso" in response.data

    with app.app_context():
        updated = db.session.get(Item, item_id)
        assert updated.name == "Teclado Mecanico"
        assert updated.points == 60

    response = client.post(f"/admin/items/{item_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    assert b"Item removido com sucesso" in response.data

    with app.app_context():
        deleted = db.session.get(Item, item_id)
        assert deleted is None


def test_admin_collection_point_crud(client, app):
    login_admin(client)

    response = client.post(
        "/admin/collection-points/new",
        data={
            "name": "Eco Ponto Sul",
            "address": "Rua Sul, 999",
            "latitude": -23.62,
            "longitude": -46.68,
            "is_active": "y",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Ponto de descarte cadastrado com sucesso" in response.data

    with app.app_context():
        point = CollectionPoint.query.filter_by(name="Eco Ponto Sul").first()
        assert point is not None
        point_id = point.id

    response = client.post(
        f"/admin/collection-points/{point_id}/edit",
        data={
            "name": "Eco Ponto Sul Atualizado",
            "address": "Rua Sul, 1000",
            "latitude": -23.63,
            "longitude": -46.69,
            "is_active": "y",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Ponto de descarte atualizado com sucesso" in response.data

    with app.app_context():
        updated = db.session.get(CollectionPoint, point_id)
        assert updated.name == "Eco Ponto Sul Atualizado"
        assert updated.address == "Rua Sul, 1000"

    response = client.post(
        f"/admin/collection-points/{point_id}/delete",
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Ponto de descarte removido com sucesso" in response.data

    with app.app_context():
        deleted = db.session.get(CollectionPoint, point_id)
        assert deleted is None


def test_admin_user_crud(client, app):
    login_admin(client)

    response = client.post(
        "/admin/users/new",
        data={
            "name": "Operador",
            "email": "operador@test.com",
            "role": "user",
            "password": "123456",
            "is_active_account": "y",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Usu\xc3\xa1rio cadastrado com sucesso" in response.data

    with app.app_context():
        user = User.query.filter_by(email="operador@test.com").first()
        assert user is not None
        user_id = user.id

    response = client.post(
        f"/admin/users/{user_id}/edit",
        data={
            "name": "Operador Atualizado",
            "email": "operador.atualizado@test.com",
            "role": "admin",
            "password": "",
            "is_active_account": "y",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Usu\xc3\xa1rio atualizado com sucesso" in response.data

    with app.app_context():
        updated = db.session.get(User, user_id)
        assert updated.name == "Operador Atualizado"
        assert updated.email == "operador.atualizado@test.com"
        assert updated.role == "admin"

    response = client.post(f"/admin/users/{user_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    assert b"Usu\xc3\xa1rio removido com sucesso" in response.data

    with app.app_context():
        deleted = db.session.get(User, user_id)
        assert deleted is None


def test_admin_search_and_pagination_items(client, app):
    login_admin(client)

    with app.app_context():
        for idx in range(12):
            db.session.add(Item(name=f"Sensor {idx}", points=10 + idx))
        db.session.add(Item(name="Bateria Premium", points=80))
        db.session.commit()

    response_search = client.get("/admin/items?q=Premium")
    assert response_search.status_code == 200
    assert b"Bateria Premium" in response_search.data

    response_page_2 = client.get("/admin/items?page=2")
    assert response_page_2.status_code == 200
    assert b"P\xc3\xa1gina 2 de" in response_page_2.data


def test_admin_company_and_reward_crud(client, app):
    login_admin(client)

    response = client.post(
        "/admin/companies/new",
        data={
            "name": "Eco Vantagens",
            "description": "Parceira de recompensas.",
            "website": "https://ecovantagens.local",
            "contact": "contato@ecovantagens.local",
            "is_active": "y",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Empresa cadastrada com sucesso" in response.data

    with app.app_context():
        company = Company.query.filter_by(name="Eco Vantagens").first()
        assert company is not None
        company_id = company.id

    response = client.post(
        f"/admin/companies/{company_id}/edit",
        data={
            "name": "Eco Vantagens Atualizada",
            "description": "Parceira de recompensas atualizada.",
            "website": "https://ecovantagens.local",
            "contact": "contato@ecovantagens.local",
            "is_active": "y",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Empresa atualizada com sucesso" in response.data

    with app.app_context():
        updated_company = db.session.get(Company, company_id)
        assert updated_company.name == "Eco Vantagens Atualizada"

    response = client.post(
        "/admin/rewards/new",
        data={
            "company_id": company_id,
            "name": "Cupom 10% OFF",
            "description": "Desconto em compras selecionadas.",
            "reward_type": "coupon",
            "points_cost": 100,
            "coupon_code": "ECO10",
            "is_active": "y",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Recompensa cadastrada com sucesso" in response.data

    with app.app_context():
        reward = Reward.query.filter_by(name="Cupom 10% OFF").first()
        assert reward is not None
        reward_id = reward.id

    response = client.post(
        f"/admin/rewards/{reward_id}/edit",
        data={
            "company_id": company_id,
            "name": "Cupom 15% OFF",
            "description": "Desconto maior.",
            "reward_type": "coupon",
            "points_cost": 120,
            "coupon_code": "ECO15",
            "is_active": "y",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Recompensa atualizada com sucesso" in response.data

    with app.app_context():
        updated_reward = db.session.get(Reward, reward_id)
        assert updated_reward.name == "Cupom 15% OFF"
        assert updated_reward.points_cost == 120

    response = client.post(f"/admin/rewards/{reward_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    assert b"Recompensa removida com sucesso" in response.data

    with app.app_context():
        deleted_reward = db.session.get(Reward, reward_id)
        assert deleted_reward is None

    response = client.post(f"/admin/companies/{company_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    assert b"Empresa removida com sucesso" in response.data

    with app.app_context():
        deleted_company = db.session.get(Company, company_id)
        assert deleted_company is None


def test_user_reward_redemption(client, app):
    with app.app_context():
        user = User.query.filter_by(email="user@test.com").first()
        user_id = user.id
        item = Item.query.filter_by(name="Celular").first()
        point = CollectionPoint.query.filter_by(name="Eco Ponto Teste").first()
        company = Company(name="Marca Verde")
        db.session.add(company)
        db.session.flush()
        reward = Reward(
            company_id=company.id,
            name="Cupom 10%",
            reward_type="coupon",
            points_cost=80,
            coupon_code="VERDE10",
        )
        db.session.add_all(
            [
                reward,
                Disposal(
                    user_id=user.id,
                    item_id=item.id,
                    collection_point_id=point.id,
                    quantity=1,
                    points_awarded=120,
                    user_latitude=-23.55,
                    user_longitude=-46.63,
                ),
            ]
        )
        db.session.commit()
        reward_id = reward.id

    client.post(
        "/auth/login",
        data={"email": "user@test.com", "password": "123456"},
        follow_redirects=True,
    )

    response = client.post(f"/user/rewards/{reward_id}/redeem", follow_redirects=True)
    assert response.status_code == 200
    assert b"Troca realizada com sucesso" in response.data

    with app.app_context():
        redeemed = Redemption.query.filter_by(reward_id=reward_id).first()
        assert redeemed is not None
        assert redeemed.points_spent == 80
        fresh_user = db.session.get(User, user_id)
        assert fresh_user.available_points == 40
