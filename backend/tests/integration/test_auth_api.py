from fastapi.testclient import TestClient

from tests.integration.helpers import DEFAULT_PASSWORD, ApiUser

REGISTER_BODY = {"email": "new@example.com", "password": "password123", "display_name": "New"}


def test_register_returns_created_user_without_password(client: TestClient) -> None:
    response = client.post("/api/auth/register", json=REGISTER_BODY)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "new@example.com"
    assert body["role"] == "USER"
    assert "password" not in body and "password_hash" not in body


def test_register_same_email_again_returns_409(client: TestClient) -> None:
    client.post("/api/auth/register", json=REGISTER_BODY)

    response = client.post("/api/auth/register", json={**REGISTER_BODY, "email": "NEW@example.com"})

    assert response.status_code == 409
    assert "already registered" in response.json()["detail"]


def test_register_with_short_password_returns_422(client: TestClient) -> None:
    response = client.post("/api/auth/register", json={**REGISTER_BODY, "password": "short"})

    assert response.status_code == 422


def test_login_returns_bearer_token(client: TestClient, user: ApiUser) -> None:
    response = client.post(
        "/api/auth/login", json={"email": user.email, "password": DEFAULT_PASSWORD}
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"


def test_login_with_wrong_password_returns_401(client: TestClient, user: ApiUser) -> None:
    response = client.post("/api/auth/login", json={"email": user.email, "password": "wrong-pass"})

    assert response.status_code == 401


def test_login_with_unknown_email_returns_401(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login", json={"email": "ghost@example.com", "password": "password123"}
    )

    assert response.status_code == 401


def test_user_endpoint_without_token_returns_401(client: TestClient) -> None:
    response = client.get("/api/me")

    assert response.status_code == 401


def test_user_endpoint_with_invalid_token_returns_401(client: TestClient) -> None:
    response = client.get("/api/me", headers={"Authorization": "Bearer not-a-jwt"})

    assert response.status_code == 401


def test_admin_endpoint_with_user_role_returns_403(client: TestClient, user: ApiUser) -> None:
    response = client.get("/api/admin/users", headers=user.headers)

    assert response.status_code == 403
