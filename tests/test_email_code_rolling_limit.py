from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.db.postgres.models.user_profile import EmailCodeRateLimitModel
from src.infrastructure.repositories.email_code_rate_limit_repository import SqlAlchemyEmailCodeRateLimitRepository


@pytest.mark.asyncio
async def test_rolling_limit_expires_each_send_separately() -> None:
    record = EmailCodeRateLimitModel(scope="registration", identifier_hash="test", recent_send_times=[])
    session = AsyncMock(spec=AsyncSession)
    session.get.return_value = record
    repo = SqlAlchemyEmailCodeRateLimitRepository(session)
    t0 = datetime(2026, 12, 14, 12, tzinfo=UTC)

    for offset in (0, 60, 120, 180, 240):
        result = await repo.reserve_send("registration", "test", t0 + timedelta(seconds=offset), 60, 5, 3600)
        assert result.allowed
    assert result.hourly_limit_reached
    assert result.retry_after_seconds == 3360

    result = await repo.reserve_send("registration", "test", t0 + timedelta(seconds=3599), 60, 5, 3600)
    assert not result.allowed
    assert result.retry_after_seconds == 1
    assert len(record.recent_send_times) == 5

    result = await repo.reserve_send("registration", "test", t0 + timedelta(seconds=3600), 60, 5, 3600)
    assert result.allowed
    assert result.retry_after_seconds == 60
    assert record.recent_send_times[0] == t0 + timedelta(seconds=60)

    result = await repo.reserve_send("registration", "test", t0 + timedelta(days=1), 60, 5, 3600)
    assert result.allowed
    assert not result.hourly_limit_reached
    assert record.recent_send_times == [t0 + timedelta(days=1)]


@pytest.mark.asyncio
async def test_legacy_row_preserves_last_send_and_expires_without_a_fixed_block() -> None:
    t0 = datetime(2026, 12, 14, 12, tzinfo=UTC)
    record = EmailCodeRateLimitModel(
        scope="password-reset", identifier_hash="test", recent_send_times=[],
        send_count=4, last_sent_at=t0, blocked_until=None,
    )
    session = AsyncMock(spec=AsyncSession)
    session.get.return_value = record
    repo = SqlAlchemyEmailCodeRateLimitRepository(session)

    result = await repo.reserve_send("password-reset", "test", t0 + timedelta(seconds=59), 60, 5, 3600)
    assert not result.allowed
    assert result.retry_after_seconds == 1

    result = await repo.reserve_send("password-reset", "test", t0 + timedelta(hours=1), 60, 5, 3600)
    assert result.allowed
    assert record.recent_send_times == [t0 + timedelta(hours=1)]
    assert record.send_count == 1
