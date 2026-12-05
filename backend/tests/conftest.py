import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.services.seed import seed_catalog

PASSWORD = "Demo1234"

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def test_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    seed_catalog(db)
    db.commit()
    db.close()
    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db():
    session = TestingSessionLocal()
    yield session
    session.close()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def create_user(client):
    def create(name="user"):
        email = f"{name}-{uuid.uuid4().hex[:8]}@example.com"
        response = client.post("/auth/register", json={"email": email, "password": PASSWORD, "display_name": f"Kayttaja {name}"})
        assert response.status_code == 201
        response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
        token = response.json()["access_token"]
        return {"email": email, "headers": {"Authorization": f"Bearer {token}"}}
    return create


@pytest.fixture
def user_a(create_user):
    return create_user("a")


@pytest.fixture
def user_b(create_user):
    return create_user("b")


@pytest.fixture
def auth_headers(user_a):
    return user_a["headers"]
