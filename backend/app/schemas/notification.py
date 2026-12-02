"""Reminder and notification schemas."""

from datetime import datetime, time

from pydantic import BaseModel, Field

from app.domain.enums import ChannelType
from app.schemas.common import OrmModel


class ReminderIn(BaseModel):
    day_of_week: int = Field(ge=0, le=6, description="0 = Monday ... 6 = Sunday")
    time: time
    channel: ChannelType = ChannelType.IN_APP
    active: bool = True


class ReminderOut(OrmModel):
    id: int
    day_of_week: int
    time: time
    channel: ChannelType
    active: bool


class NotificationOut(OrmModel):
    id: int
    message: str
    is_read: bool
    created_at: datetime


class NotificationPage(BaseModel):
    items: list[NotificationOut]
    total: int
    unread: int
