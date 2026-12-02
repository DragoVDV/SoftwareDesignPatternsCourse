from fastapi.testclient import TestClient

from tests.integration.helpers import ApiUser


def test_admin_lists_users_with_total(client: TestClient, admin: ApiUser, user: ApiUser) -> None:
    response = client.get("/api/admin/users?limit=1", headers=admin.headers)

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert len(body["items"]) == 1


def test_admin_promotes_user_to_admin(client: TestClient, admin: ApiUser, user: ApiUser) -> None:
    response = client.patch(
        f"/api/admin/users/{user.id}/role", json={"role": "ADMIN"}, headers=admin.headers
    )

    assert response.status_code == 200
    assert client.get("/api/admin/users", headers=user.headers).status_code == 200


def test_admin_cannot_remove_own_admin_role(client: TestClient, admin: ApiUser) -> None:
    response = client.patch(
        f"/api/admin/users/{admin.id}/role", json={"role": "USER"}, headers=admin.headers
    )

    assert response.status_code == 400


def test_change_role_of_missing_user_returns_404(client: TestClient, admin: ApiUser) -> None:
    response = client.patch(
        "/api/admin/users/999/role", json={"role": "ADMIN"}, headers=admin.headers
    )

    assert response.status_code == 404
