from fastapi.testclient import TestClient

from tests.integration.helpers import ApiUser, complete_workout, create_user


def test_workout_creates_unread_notifications(
    client: TestClient, user: ApiUser, cardio_workout_id: int
) -> None:
    complete_workout(client, user, cardio_workout_id)

    page = client.get("/api/notifications", headers=user.headers).json()

    assert page["total"] == page["unread"] == 2
    messages = [item["message"] for item in page["items"]]
    assert any("Перше тренування" in message for message in messages)


def test_mark_one_and_all_as_read(
    client: TestClient, user: ApiUser, cardio_workout_id: int
) -> None:
    complete_workout(client, user, cardio_workout_id)
    first = client.get("/api/notifications", headers=user.headers).json()["items"][0]

    read = client.patch(f"/api/notifications/{first['id']}/read", headers=user.headers)
    after_one = client.get("/api/notifications", headers=user.headers).json()["unread"]
    read_all = client.patch("/api/notifications/read-all", headers=user.headers)

    assert read.json()["is_read"] is True
    assert after_one == 1
    assert read_all.json() == {"updated": 1}
    assert client.get("/api/notifications", headers=user.headers).json()["unread"] == 0


def test_cannot_read_other_users_notification(
    client: TestClient, user: ApiUser, cardio_workout_id: int
) -> None:
    complete_workout(client, user, cardio_workout_id)
    notification_id = client.get("/api/notifications", headers=user.headers).json()["items"][0][
        "id"
    ]
    stranger = create_user(client, "stranger@example.com")

    response = client.patch(f"/api/notifications/{notification_id}/read", headers=stranger.headers)

    assert response.status_code == 404
