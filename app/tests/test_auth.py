"""Module for Flower Shop API."""

def test_register_user(client):
    response = client.post("/auth/register", json={
        "username": "newuser",
        "email": "new@example.com",
        "password": "password123"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "new@example.com"
    assert "id" in data

def test_register_duplicate_username(client):
    # Регистрируем первого пользователя
    client.post("/auth/register", json={
        "username": "duplicate",
        "email": "first@example.com",
        "password": "password123"
    })
    # Пытаемся зарегистрировать с тем же username
    response = client.post("/auth/register", json={
        "username": "duplicate",
        "email": "second@example.com",
        "password": "password123"
    })
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]

def test_login_success(client, auth_token):
    assert auth_token is not None
    assert len(auth_token) > 0

def test_login_wrong_password(client):
    # Регистрируем пользователя
    client.post("/auth/register", json={
        "username": "wrongpass",
        "email": "wrong@example.com",
        "password": "correctpass"
    })
    # Пытаемся войти с неверным паролем
    response = client.post("/auth/login", data={
        "username": "wrongpass",
        "password": "wrongpass"
    })
    assert response.status_code == 401

def test_protected_endpoint_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401

def test_protected_endpoint_with_token(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
