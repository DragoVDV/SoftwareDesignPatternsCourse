"""Workout reminders and in-app notifications."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Response, status

from app.api.deps import CurrentUser, Services
from app.schemas.common import ErrorResponse, PageParams
from app.schemas.notification import NotificationOut, NotificationPage, ReminderIn, ReminderOut

router = APIRouter(tags=["notifications"])

NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "Not found or not yours"}
}


@router.get("/reminders", summary="My reminders")
def list_reminders(user: CurrentUser, services: Services) -> list[ReminderOut]:
    return [ReminderOut.model_validate(item) for item in services.reminders.list_reminders(user)]


@router.post(
    "/reminders",
    status_code=status.HTTP_201_CREATED,
    summary="Create a reminder (day of week, time, channel)",
)
def create_reminder(data: ReminderIn, user: CurrentUser, services: Services) -> ReminderOut:
    return ReminderOut.model_validate(services.reminders.create(user, data))


@router.put("/reminders/{reminder_id}", summary="Update a reminder", responses=NOT_FOUND)
def update_reminder(
    reminder_id: int, data: ReminderIn, user: CurrentUser, services: Services
) -> ReminderOut:
    return ReminderOut.model_validate(services.reminders.update(user, reminder_id, data))


@router.delete(
    "/reminders/{reminder_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a reminder",
    responses=NOT_FOUND,
)
def delete_reminder(reminder_id: int, user: CurrentUser, services: Services) -> Response:
    services.reminders.delete(user, reminder_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/notifications", summary="My notifications with the unread counter")
def list_notifications(
    user: CurrentUser, services: Services, page: Annotated[PageParams, Depends()]
) -> NotificationPage:
    return services.inbox.page(user, page.limit, page.offset)


@router.patch(
    "/notifications/read-all",
    summary="Mark all my notifications as read",
)
def mark_all_read(user: CurrentUser, services: Services) -> dict[str, int]:
    return {"updated": services.inbox.mark_all_read(user)}


@router.patch(
    "/notifications/{notification_id}/read",
    summary="Mark a notification as read",
    responses=NOT_FOUND,
)
def mark_read(notification_id: int, user: CurrentUser, services: Services) -> NotificationOut:
    return NotificationOut.model_validate(services.inbox.mark_read(user, notification_id))
