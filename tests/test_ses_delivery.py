import re
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch

import pytest

from src.entities.exceptions.registration import EmailDeliveryError
from src.infrastructure.config.settings import Settings
from src.infrastructure.integrations.ses_email import SesVerificationEmailGateway
from src.interface.dependencies.email import verification_email


@pytest.mark.parametrize("sender", ["", "sender@example.org\r\nBcc: user@example.org"])
def test_ses_requires_a_sender(sender: str) -> None:
    with pytest.raises(RuntimeError, match="verified sender"):
        verification_email(Settings(email_sender_email=sender))


@pytest.mark.asyncio
async def test_ses_registration_reset_and_delivery_error() -> None:
    gateway = verification_email(Settings(email_sender_email="test@example.org"))
    assert isinstance(gateway, SesVerificationEmailGateway)
    client = Mock()
    with patch("src.infrastructure.integrations.ses_email._client", return_value=client):
        await gateway.send_verification_code("user@example.org", "<test>", "012345", 10)
        data = client.send_email.call_args.kwargs
        assert data["FromEmailAddress"] == "InkFig <test@example.org>"
        assert data["Destination"] == {"ToAddresses": ["user@example.org"]}
        body = data["Content"]["Simple"]["Body"]
        assert "&lt;test&gt;" in body["Html"]["Data"] and "012345" in body["Text"]["Data"]
        assert "registration" in body["Html"]["Data"]
        await gateway.send_password_reset_code("user@example.org", "User", "234567", 5)
        data = client.send_email.call_args.kwargs["Content"]["Simple"]
        assert "reset" in data["Subject"]["Data"] and "5 minutes" in data["Body"]["Text"]["Data"]
        client.send_email.side_effect = RuntimeError("private")
        with pytest.raises(EmailDeliveryError) as exc:
            await gateway.send_password_reset_code("user@example.org", "User", "234567", 5)
        assert "private" not in str(exc.value)
        assert client.send_email.call_count == 3


@pytest.mark.asyncio
async def test_all_ses_messages_share_the_inkfig_card() -> None:
    gateway = SesVerificationEmailGateway("test@example.org", "InkFig")
    recipient = "user@example.org"
    deadline = datetime(2026, 12, 15, 18, 30, tzinfo=timezone(timedelta(hours=2)))
    client = Mock()
    with patch("src.infrastructure.integrations.ses_email._client", return_value=client):
        await gateway.send_verification_code(recipient, "Test", "012345", 10)
        await gateway.send_password_reset_code(recipient, "Test", "234567", 5)
        await gateway.send_account_status(recipient, False, "<test> & spam", 1, deadline)
        await gateway.send_account_status(recipient, False, "Reason", None, None)
        await gateway.send_account_status(recipient, True, "old reason", 1, deadline)

    emails = [call.kwargs["Content"]["Simple"] for call in client.send_email.call_args_list]
    messages = [email["Body"] for email in emails]
    assert len(messages) == 5
    for index, message in enumerate(messages):
        html, text = message["Html"]["Data"], message["Text"]["Data"]
        assert html.count('src="https://inkfig-hu.com/email-logo.png"') == 1
        assert "background:#171d11" in html and "border:1px solid #617d2b" in html
        assert ("letter-spacing:7px" in html) == (index < 2)
        assert 'lang="en" dir="ltr"' in html and 'lang="ar"' not in html
        assert not re.search(r"[\u0600-\u06ff]", emails[index]["Subject"]["Data"] + html + text)
        assert "<div" not in text
    timed, permanent, restored = messages[2:]
    assert "&lt;test&gt; &amp; spam" in timed["Html"]["Data"]
    assert "<test> & spam" in timed["Text"]["Data"]
    for part in ("Html", "Text"):
        assert "Account suspended" in timed[part]["Data"] and "Reason" in timed[part]["Data"]
        assert "Account restored" in restored[part]["Data"]
        assert "2026-12-15 16:30 UTC" in timed[part]["Data"]
        assert "1 hour." in timed[part]["Data"]
        assert "until an administrator lifts it" in permanent[part]["Data"]
        assert "UTC" not in permanent[part]["Data"]
        assert "Other restrictions" in restored[part]["Data"]
        assert "old reason" not in restored[part]["Data"] and "UTC" not in restored[part]["Data"]


@pytest.mark.asyncio
async def test_suspension_preserves_the_reviewers_original_reason() -> None:
    gateway = SesVerificationEmailGateway("test@example.org", "InkFig")
    with patch("src.infrastructure.integrations.ses_email._client") as client:
        await gateway.send_account_status("user@example.org", False, "<test> & سبب", None, None)
        body = client.return_value.send_email.call_args.kwargs["Content"]["Simple"]["Body"]
        assert "&lt;test&gt; &amp; سبب" in body["Html"]["Data"]
        assert "Reason\n<test> & سبب" in body["Text"]["Data"]
