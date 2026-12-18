import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from typing import Literal

from src.entities.dto.authentication import (
    PasswordResetRequestResponse,
    PasswordResetVerifyResponse,
)
from src.entities.dto.email_code_rate_limit import EmailCodeRateDecision
from src.entities.exceptions.email_code_rate_limit import EmailCodeRateLimitExceededError
from src.entities.exceptions.authentication import (
    PasswordResetUnavailableError,
    PasswordResetAttemptsExceededError,
    PasswordResetCodeExpiredError,
    PasswordResetCodeInvalidError,
    PasswordResetTokenInvalidError,
    AccountAdminSuspendedError,
)
from src.entities.repositories.authentication import AuthenticationRepository
from src.entities.repositories.email_code_rate_limit import EmailCodeRateLimitRepository
from src.entities.repositories.password_reset import (
    PasswordResetEmailGateway,
    PasswordResetRepository,
)
from src.entities.repositories.registration import PasswordHasher
from src.entities.enums.account_status import AccountStatus


class PasswordResetService:
    def __init__(
        self,
        authentication_repository: AuthenticationRepository,
        reset_repository: PasswordResetRepository,
        email_gateway: PasswordResetEmailGateway,
        password_hasher: PasswordHasher,
        secret: str,
        code_ttl_minutes: int = 10,
        max_attempts: int = 5,
        reset_token_minutes: int = 10,
        rate_limit_repository: EmailCodeRateLimitRepository | None = None,
        resend_cooldown_seconds: int = 60,
        max_sends_per_hour: int = 5,
        hourly_block_seconds: int = 3600,
    ) -> None:
        if not secret:
            raise RuntimeError("JWT secret is required for password-reset tokens.")
        self._authentication_repository = authentication_repository
        self._reset_repository = reset_repository
        self._email_gateway = email_gateway
        self._password_hasher = password_hasher
        self._secret = secret.encode()
        self._code_ttl_minutes = code_ttl_minutes
        self._max_attempts = max_attempts
        self._reset_token_minutes = reset_token_minutes
        self._rate_limit_repository = rate_limit_repository
        self._resend_cooldown_seconds = resend_cooldown_seconds
        self._max_sends_per_hour = max_sends_per_hour
        self._hourly_block_seconds = hourly_block_seconds

    async def request(self, email: str, destination: Literal["primary", "backup"] | None = None) -> PasswordResetRequestResponse:
        user = await self._authentication_repository.find_user_by_email(email)
        if user is not None and user.account_status == AccountStatus.ADMIN_SUSPENDED:
            denied = await self._reserve_email_send(f"ineligible:{email}")
            if not denied.allowed:
                raise EmailCodeRateLimitExceededError(denied.retry_after_seconds)
            raise AccountAdminSuspendedError
        if user is not None and user.email_verified_at is not None and user.backup_email and destination is None:
            return PasswordResetRequestResponse(
                destination_required=True,
                message="Choose primary or backup email before sending a reset code.",
                resend_after_seconds=0,
            )
        # An ineligible request before verification must not suppress the first
        # actual reset code immediately after the user finishes verification.
        eligible = user is not None and user.email_verified_at is not None
        rate = await self._reserve_email_send(email if eligible else f"ineligible:{email}")
        response = PasswordResetRequestResponse(
            expires_in_seconds=self._code_ttl_minutes * 60,
            resend_after_seconds=rate.retry_after_seconds,
            hourly_limit_reached=rate.hourly_limit_reached,
        )
        if not rate.allowed:
            raise EmailCodeRateLimitExceededError(rate.retry_after_seconds)
        if user is None or user.email_verified_at is None:
            raise PasswordResetUnavailableError
        delivery_email = user.backup_email if destination == "backup" else user.email
        if not delivery_email:
            raise PasswordResetUnavailableError
        code = f"{secrets.randbelow(1_000_000):06d}"
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=self._code_ttl_minutes)
        created = await self._reset_repository.create_challenge(
            user.user_id, self._hash(f"code:{user.user_id}:{code}"), expires_at,
            self._max_attempts,
            expected_backup_email=user.backup_email,
        )
        if not created:
            raise PasswordResetUnavailableError
        await self._email_gateway.send_password_reset_code(
            delivery_email, user.full_name, code, self._code_ttl_minutes
        )
        return response

    async def _reserve_email_send(self, email: str) -> EmailCodeRateDecision:
        if self._rate_limit_repository is None:
            return EmailCodeRateDecision(
                allowed=True,
                retry_after_seconds=self._resend_cooldown_seconds,
            )
        return await self._rate_limit_repository.reserve_send(
            "password-reset",
            self._hash(f"rate-limit:{email}"),
            datetime.now(timezone.utc),
            self._resend_cooldown_seconds,
            self._max_sends_per_hour,
            self._hourly_block_seconds,
        )

    async def verify(self, email: str, code: str) -> PasswordResetVerifyResponse:
        challenge = await self._reset_repository.get_pending(email)
        if challenge is None:
            raise PasswordResetCodeInvalidError
        now = datetime.now(timezone.utc)
        if challenge.expires_at <= now:
            raise PasswordResetCodeExpiredError
        if challenge.attempts >= challenge.max_attempts:
            raise PasswordResetAttemptsExceededError
        expected = self._hash(f"code:{challenge.user_id}:{code}")
        if not hmac.compare_digest(challenge.code_hash, expected):
            await self._reset_repository.record_failed_attempt(challenge.challenge_id)
            if challenge.attempts + 1 >= challenge.max_attempts:
                raise PasswordResetAttemptsExceededError
            raise PasswordResetCodeInvalidError
        token = secrets.token_urlsafe(48)
        token_expires = now + timedelta(minutes=self._reset_token_minutes)
        await self._reset_repository.verify_challenge(
            challenge.challenge_id, self._hash(f"token:{token}"), token_expires, now
        )
        return PasswordResetVerifyResponse(
            reset_token=token, expires_in_seconds=self._reset_token_minutes * 60
        )

    async def confirm(self, email: str, reset_token: str, password: str) -> None:
        changed = await self._reset_repository.reset_password(
            email, self._hash(f"token:{reset_token}"),
            self._password_hasher.hash(password), datetime.now(timezone.utc)
        )
        if not changed:
            raise PasswordResetTokenInvalidError

    def _hash(self, value: str) -> str:
        return hmac.new(self._secret, value.encode(), hashlib.sha256).hexdigest()
