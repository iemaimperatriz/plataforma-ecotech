def login(client, email: str, password: str):
    return client.post(
        "/auth/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def test_user_cannot_access_admin_routes(client):
    login(client, "user@test.com", "123456")
    response = client.get("/admin/dashboard")
    assert response.status_code == 403


def test_admin_cannot_access_user_routes(client):
    login(client, "admin@test.com", "123456")
    response = client.get("/user/dashboard")
    assert response.status_code == 403


def test_unauthenticated_redirects_to_login(client):
    response = client.get("/user/dashboard", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]
