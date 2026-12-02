from unittest.mock import Mock

import pytest

from app.domain.enums import ChannelType
from app.domain.errors import BusinessRuleError
from app.domain.notifications import (
    EmailChannelAdapter,
    InAppChannel,
    NotificationService,
    PushChannelAdapter,
    Recipient,
)

ANNA = Recipient(user_id=7, email="anna@example.com", display_name="Anna <3")


def test_email_adapter_converts_message_to_mail_call() -> None:
    mail_client = Mock()

    EmailChannelAdapter(mail_client).send(ANNA, "Час тренуватися")

    mail_client.send_mail.assert_called_once_with(
        to="anna@example.com",
        subject="FitApp: нагадування",
        html="<p>Привіт, Anna &lt;3!</p><p>Час тренуватися</p>",
    )


def test_push_adapter_sends_payload_to_user_topic() -> None:
    push_client = Mock()

    PushChannelAdapter(push_client).send(ANNA, "Час тренуватися")

    push_client.send_to_token.assert_called_once_with(
        "user-7", {"title": "FitApp", "body": "Час тренуватися"}
    )


def test_in_app_channel_saves_message_for_user() -> None:
    store = Mock()

    InAppChannel(store).send(ANNA, "Привіт")

    store.save.assert_called_once_with(7, "Привіт")


def test_service_sends_through_channel_of_requested_type() -> None:
    email, push = Mock(), Mock()
    service = NotificationService()
    service.register(ChannelType.EMAIL, email)
    service.register(ChannelType.PUSH, push)

    service.notify(ANNA, "Hi", ChannelType.PUSH)

    push.send.assert_called_once_with(ANNA, "Hi")
    email.send.assert_not_called()


def test_service_rejects_unregistered_channel() -> None:
    with pytest.raises(BusinessRuleError):
        NotificationService().notify(ANNA, "Hi", ChannelType.EMAIL)
