from unittest.mock import MagicMock

import pytest

from app.core import clients
from app.core.clients import PushMessagingClient, SmtpMailClient


def test_smtp_client_sends_html_mail(monkeypatch: pytest.MonkeyPatch) -> None:
    smtp_class = MagicMock()
    monkeypatch.setattr(clients.smtplib, "SMTP", smtp_class)

    SmtpMailClient("mail.local", 2525, "noreply@fitapp.dev", dry_run=False).send_mail(
        "anna@example.com", "Hi", "<p>Hello</p>"
    )

    smtp_class.assert_called_once_with("mail.local", 2525)
    sent = smtp_class.return_value.__enter__.return_value.send_message.call_args.args[0]
    assert (sent["To"], sent["Subject"]) == ("anna@example.com", "Hi")


def test_push_client_only_logs(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level("INFO")

    PushMessagingClient(dry_run=False).send_to_token("user-1", {"body": "Hi"})

    assert "not delivered" in caplog.text
