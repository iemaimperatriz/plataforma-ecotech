def login(client, email: str, password: str):
    return client.post(
        "/auth/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def test_login_user_redirects_to_user_dashboard(client):
    response = login(client, "user@test.com", "123456")
    assert response.status_code == 200
    assert b"Painel do Usu\xc3\xa1rio" in response.data


def test_login_admin_redirects_to_admin_dashboard(client):
    response = login(client, "admin@test.com", "123456")
    assert response.status_code == 200
    assert b"Dashboard administrativo" in response.data


def test_register_creates_new_user(client):
    response = client.post(
        "/auth/register",
        data={
            "name": "Novo Usuario",
            "email": "novo@test.com",
            "password": "123456",
            "confirm_password": "123456",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Conta criada com sucesso" in response.data
