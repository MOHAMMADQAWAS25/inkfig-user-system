"""Transactional SES delivery. Codes, cooldowns and expiry belong to the services."""
import asyncio
from functools import lru_cache
from html import escape
from typing import Any

from src.entities.exceptions.registration import EmailDeliveryError


@lru_cache
def _client() -> Any:
    import boto3  # type: ignore[import-untyped]
    from botocore.config import Config  # type: ignore[import-untyped]

    # The server may have accepted the first send before a transport error.
    return boto3.client("sesv2", config=Config(
        connect_timeout=3, read_timeout=7, retries={"total_max_attempts": 1},
    ))


class SesVerificationEmailGateway:
    def __init__(self, sender: str, name: str) -> None:
        if not sender or not name or any(c in name + sender for c in "\n\r<>"):
            raise RuntimeError("SES requires a verified sender.")
        self.sender = f"{name} <{sender}>"

    async def send_verification_code(
        self, email: str, full_name: str, code: str, expires_minutes: int
    ) -> None:
        await self._send(email, full_name, code, expires_minutes,
                         "Verify your InkFig email", "complete your InkFig registration")

    async def send_password_reset_code(
        self, email: str, full_name: str, code: str, expires_minutes: int
    ) -> None:
        await self._send(email, full_name, code, expires_minutes,
                         "Your InkFig password reset code", "reset your InkFig password")

    async def _send(
        self, address: str, name: str, code: str, minutes: int, subject: str, purpose: str
    ) -> None:
        intro = f"Hello {name}, use this code to {purpose}."
        footer = (f"This code expires in {minutes} minutes. Never share your code. "
                  "If you did not request it, you can ignore this email.")
        html = f"""<div style="max-width:540px;padding:32px;margin:auto;background:#171d11;
color:#fffdf0;font:16px/1.55 Arial,sans-serif;border-radius:14px">
<img src="https://inkfig-hu.com/email-logo.png" width="128" alt="InkFig">
<p>{escape(intro)}</p><div style="text-align:center;font-size:32px;letter-spacing:7px;
font-weight:bold;padding:16px;background:#10140c;border:1px solid #617d2b;
border-radius:12px">{escape(code)}</div><p>{escape(footer)}</p></div>"""

        def deliver() -> None:
            _client().send_email(
                FromEmailAddress=self.sender,
                Destination={"ToAddresses": [address]},
                Content={"Simple": {
                    "Subject": {"Data": subject, "Charset": "UTF-8"},
                    "Body": {
                        "Html": {"Data": html, "Charset": "UTF-8"},
                        "Text": {"Data": f"{intro}\n\n{code}\n\n{footer}", "Charset": "UTF-8"},
                    },
                }},
            )

        try:
            await asyncio.to_thread(deliver)
        except Exception:
            raise EmailDeliveryError("Could not send the verification email.") from None
