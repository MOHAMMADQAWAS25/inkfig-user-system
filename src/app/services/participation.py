import hashlib
import hmac
import secrets
from datetime import datetime, timezone
from typing import Protocol
from uuid import UUID

from src.entities.dto.participation import (
    ParticipationDenied, ParticipationRequest, ParticipationResult, ParticipationState,
)
from src.entities.repositories.email_code_rate_limit import EmailCodeRateLimitRepository


class ParticipationStore(Protocol):
    async def retry_after(self, identifier: str, cooldown: int) -> int: ...
    async def load(self, user: UUID, event: UUID, source: UUID | None, *, lock: bool) -> ParticipationState: ...
    async def issue(self, user: UUID, event: UUID, fingerprint: bytes, digest: str, ttl: int) -> None: ...
    async def fail(self, user: UUID, event: UUID, exhausted: bool) -> None: ...
    async def confirm(self, user: UUID, event: UUID, fingerprint: bytes) -> None: ...


class ParticipationMailer(Protocol):
    async def send_participation_code(self, address: str, name: str, exhibition: str,
                                      code: str, minutes: int) -> None: ...


class ParticipationService:
    def __init__(self, store: ParticipationStore, limits: EmailCodeRateLimitRepository,
                 mail: ParticipationMailer, secret: str, ttl: int, attempts: int,
                 cooldown: int, sends: int, window: int) -> None:
        self.store, self.limits, self.mail = store, limits, mail
        self.secret = secret.encode()
        self.ttl, self.attempts = ttl, attempts
        self.cooldown, self.sends, self.window = cooldown, sends, window

    def digest(self, value: str) -> str:
        return hmac.new(self.secret, value.encode(), hashlib.sha256).hexdigest()

    async def run(self, user: UUID, event: UUID, request: ParticipationRequest) -> ParticipationResult:
        state = await self.store.load(user, event, request.source_id, lock=request.action == "verify")
        result = ParticipationResult(verified=state.verified, exhibition_name=state.exhibition,
                                     masked_email=state.email[:2] + "****" + state.email[6:],
                                     expires_in_seconds=state.remaining)
        identifier = self.digest(f"participation-limit:{user}")
        if request.action == "status" and not state.verified:
            result.resend_after_seconds = await self.store.retry_after(identifier, self.cooldown)
        if state.verified or request.action == "status":
            return result
        prefix = f"inkfig-participation:{user}:{event}:{state.fingerprint.hex()}:"
        if request.action == "send":
            # One budget per student across all events, separate from password recovery.
            rate = await self.limits.reserve_send(
                "participation", identifier, datetime.now(timezone.utc),
                self.cooldown, self.sends, self.window,
            )
            if not rate.allowed:
                raise ParticipationDenied("limited", rate.retry_after_seconds)
            # Reserving the budget commits. Re-read eligibility and the destination.
            current = await self.store.load(user, event, request.source_id, lock=True)
            if current.fingerprint != state.fingerprint:
                raise ParticipationDenied("changed")
            if current.verified:
                return result.model_copy(update={"verified": True, "expires_in_seconds": 0})
            code = f"{secrets.randbelow(1_000_000):06d}"
            await self.mail.send_participation_code(current.email, current.name, current.exhibition, code, self.ttl)
            await self.store.issue(user, event, current.fingerprint, self.digest(prefix + code), self.ttl)
            return result.model_copy(update={"expires_in_seconds": self.ttl * 60,
                                             "resend_after_seconds": rate.retry_after_seconds})
        if not state.remaining or not state.code_hash:
            raise ParticipationDenied("expired")
        if state.attempts >= self.attempts:
            raise ParticipationDenied("attempts")
        if not hmac.compare_digest(state.code_hash, self.digest(prefix + str(request.code))):
            exhausted = state.attempts + 1 >= self.attempts
            await self.store.fail(user, event, exhausted)
            raise ParticipationDenied("attempts" if exhausted else "invalid")
        await self.store.confirm(user, event, state.fingerprint)
        return result.model_copy(update={"verified": True, "expires_in_seconds": 0})
