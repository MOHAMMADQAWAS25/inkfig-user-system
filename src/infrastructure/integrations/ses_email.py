"""Transactional SES delivery. Codes, cooldowns and expiry belong to the services."""
import asyncio
from datetime import datetime, timezone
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


def _inkfig_card(intro: str, highlight: str, footer: str, *, code: bool = False) -> str:
    emphasis = "font-size:32px;letter-spacing:7px" if code else "font-size:20px"
    return f"""<div style="max-width:540px;padding:32px;margin:auto;background:#171d11;
color:#fffdf0;font:16px/1.55 Arial,sans-serif;border-radius:14px;overflow-wrap:anywhere">
<img src="https://inkfig-hu.com/email-logo.png" width="128" alt="InkFig">
{intro}<div style="text-align:center;{emphasis};
font-weight:bold;padding:16px;background:#10140c;border:1px solid #617d2b;
border-radius:12px">{escape(highlight)}</div>{footer}</div>"""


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
        html = _inkfig_card(f"<p>{escape(intro)}</p>", code, f"<p>{escape(footer)}</p>", code=True)

        await self._deliver(address, subject, html, f"{intro}\n\n{code}\n\n{footer}")

    async def send_account_status(self, address: str, active: bool, reason: str | None,
                                  duration_hours: int | None, expires_at: datetime | None) -> None:
        subject = "InkFig account restored" if active else "InkFig account suspended"
        if active:
            status = "Account restored · تم تفعيل الحساب"
            english = "You can sign in to InkFig again. Other restrictions may still apply."
            arabic = "يمكنك تسجيل الدخول إلى InkFig مجددًا. قد تبقى قيود أخرى."
        else:
            status = "Account suspended · تم تعليق الحساب"
            english = "You cannot sign in while your InkFig account is suspended."
            arabic = "لا يمكنك تسجيل الدخول إلى InkFig أثناء تعليق حسابك."
            if expires_at is None:
                english += " The suspension remains until an administrator lifts it."
                arabic += " يستمر التعليق حتى يرفعه المسؤول."
            else:
                end = expires_at.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
                if duration_hours:
                    english += f" Duration: {duration_hours} {'hour' if duration_hours == 1 else 'hours'}."
                    arabic += f" المدة: {duration_hours} ساعة."
                english += f" Access resumes at {end}."
                arabic += f" ينتهي التعليق في {end}."
        details = f'<p lang="en" dir="ltr">{english}</p><p lang="ar" dir="rtl">{arabic}</p>'
        body = f"{status}\n\n{english}\n\n{arabic}"
        if not active and reason:
            details += f'<strong>Reason / السبب</strong><p dir="auto">{escape(reason)}</p>'
            body += f"\n\nReason / السبب\n{reason}"
        await self._deliver(address, subject, _inkfig_card("", status, details), body)

    async def _deliver(self, address: str, subject: str, html: str, body: str) -> None:
        def deliver() -> None:
            _client().send_email(
                FromEmailAddress=self.sender,
                Destination={"ToAddresses": [address]},
                Content={"Simple": {
                    "Subject": {"Data": subject, "Charset": "UTF-8"},
                    "Body": {
                        "Html": {"Data": html, "Charset": "UTF-8"},
                        "Text": {"Data": body, "Charset": "UTF-8"},
                    },
                }},
            )

        try:
            await asyncio.to_thread(deliver)
        except Exception:
            raise EmailDeliveryError("Could not send the verification email.") from None
