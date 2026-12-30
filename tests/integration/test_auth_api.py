def test_user_registration(client):
    response = client.post("/api/auth/register", json={
        "name": "Areeba",
        "email": "areeba@example.com",
        "password": "StrongPass123"
    })

    assert response.status_code == 201
    assert response.json["success"] is True


def test_duplicate_email_registration(client):
    data = {
        "name": "Areeba",
        "email": "areeba@example.com",
        "password": "StrongPass123"
    }

    client.post("/api/auth/register", json=data)
    response = client.post("/api/auth/register", json=data)

    assert response.status_code == 400
    assert response.json["success"] is False


def test_successful_login(client):
    client.post("/api/auth/register", json={
        "name": "Areeba",
        "email": "areeba@example.com",
        "password": "StrongPass123"
    })

    response = client.post("/api/auth/login", json={
        "email": "areeba@example.com",
        "password": "StrongPass123"
    })

    assert response.status_code == 200
    assert response.json["success"] is True
    assert "access_token" in response.json


def test_login_with_wrong_password(client):
    client.post("/api/auth/register", json={
        "name": "Areeba",
        "email": "areeba@example.com",
        "password": "StrongPass123"
    })

    response = client.post("/api/auth/login", json={
        "email": "areeba@example.com",
        "password": "WrongPass123"
    })

    assert response.status_code == 401
    assert response.json["success"] is False


def test_registration_missing_fields(client):
    response = client.post("/api/auth/register", json={
        "name": "Areeba"
    })

    assert response.status_code == 400
    assert response.json["success"] is False


def test_me_endpoint_without_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_me_endpoint_with_valid_token(client):
    client.post("/api/auth/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "StrongPass123"
    })

    login_response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "StrongPass123"
    })

    token = login_response.get_json()["access_token"]

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.get_json()["user"]["email"] == "test@example.com"


def test_me_endpoint_with_invalid_token(client):
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid.token.value"}
    )

    assert response.status_code == 401
