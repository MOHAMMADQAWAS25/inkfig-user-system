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
