from app.models.user import User

EMAIL = "test-user@example.com"
PASSWORD = "Demo1234"


def register(client, email=EMAIL, password=PASSWORD):
    return client.post("/auth/register", json={"email": email, "password": password, "display_name": "Test User"})


def login(client, email=EMAIL, password=PASSWORD):
    return client.post("/auth/login", json={"email": email, "password": password})


def test_register_success(client, db):
    response = register(client)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == EMAIL
    assert body["display_name"] == "Test User"
    assert "password" not in body
    assert "password_hash" not in body

    user = db.query(User).filter(User.email == EMAIL).first()
    assert user.password_hash != PASSWORD


def test_duplicate_register_returns_409(client):
    assert register(client).status_code == 201

    response = register(client)
    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"

    response = register(client, email="TEST-USER@example.com")
    assert response.status_code == 409


def test_login_success(client):
    register(client)

    response = login(client)
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_wrong_password_returns_401(client):
    register(client)

    response = login(client, password="Wrong1234")
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_unknown_email_returns_401(client):
    response = login(client, email="nobody@example.com")
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_me_without_token_returns_401(client):
    assert client.get("/auth/me").status_code == 401


def test_me_with_bad_token_returns_401(client):
    response = client.get("/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401


def test_register_login_me(client):
    register(client)
    token = login(client).json()["access_token"]

    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == EMAIL


def test_auth_headers_fixture(client, user_a, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == user_a["email"]
