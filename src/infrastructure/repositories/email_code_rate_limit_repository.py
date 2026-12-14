from datetime import datetime, timedelta
from math import ceil

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.dto.email_code_rate_limit import EmailCodeRateDecision
from src.infrastructure.db.postgres.models.user_profile import EmailCodeRateLimitModel


class SqlAlchemyEmailCodeRateLimitRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def reserve_send(
        self,
        scope: str,
        identifier_hash: str,
        now: datetime,
        cooldown_seconds: int,
        max_sends: int,
        window_seconds: int,
    ) -> EmailCodeRateDecision:
        lock_key = f"{scope}:{identifier_hash}"
        await self._session.execute(
            select(func.pg_advisory_xact_lock(func.hashtextextended(lock_key, 0)))
        )
        record = await self._session.get(
            EmailCodeRateLimitModel,
            {"scope": scope, "identifier_hash": identifier_hash},
        )
        if record is None:
            record = EmailCodeRateLimitModel(
                scope=scope,
                identifier_hash=identifier_hash,
                recent_send_times=[],
            )
            self._session.add(record)

        sends = record.recent_send_times
        if record.last_sent_at is not None:
            # Older releases recorded only the most recent send.
            if not sends or record.last_sent_at > sends[-1]:
                sends = [*sends, record.last_sent_at]
        window = timedelta(seconds=window_seconds)
        recent = [sent_at for sent_at in sends if sent_at > now - window]
        cooldown = timedelta(seconds=cooldown_seconds)
        next_send = max(now, sends[-1] + cooldown) if sends else now
        if len(recent) >= max_sends:
            next_send = max(next_send, recent[-max_sends] + window)
        if next_send > now:
            await self._session.commit()
            return EmailCodeRateDecision(
                allowed=False,
                retry_after_seconds=ceil((next_send - now).total_seconds()),
                hourly_limit_reached=len(recent) >= max_sends,
            )

        recent.append(now)
        record.recent_send_times = recent
        record.last_sent_at = now
        # Preserve compatibility if the previous API version is restored.
        record.send_count = len(recent)
        hourly_limit_reached = len(recent) >= max_sends
        window_opens = recent[0] + window if hourly_limit_reached else None
        record.blocked_until = window_opens
        retry_after = cooldown_seconds
        if window_opens is not None:
            retry_after = max(retry_after, ceil((window_opens - now).total_seconds()))
        await self._session.commit()
        return EmailCodeRateDecision(
            allowed=True,
            retry_after_seconds=retry_after,
            hourly_limit_reached=hourly_limit_reached,
        )
