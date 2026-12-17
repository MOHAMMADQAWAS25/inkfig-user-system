from pathlib import Path
from typing import cast
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.interface.api.routes.notifications import unread_count
from src.interface.dependencies.authorization import Principal


@pytest.mark.asyncio
async def test_unread_summary_never_loads_notification_rows() -> None:
    session = AsyncMock(spec=AsyncSession)
    session.scalar.return_value = 7
    principal = MagicMock(user_id=uuid4())
    result = await unread_count(cast(Principal, principal), cast(AsyncSession, session))
    assert result.unread_count == 7
    sql = str(session.scalar.call_args.args[0])
    assert "count(*)" in sql and "recipient_user_id=:recipient" in sql
    session.execute.assert_not_awaited()


def test_exhibition_notification_migration_preserves_social_upserts_and_history() -> None:
    sql = (Path(__file__).parents[1] / "migrations/20261019_023_exhibition_notifications.sql").read_text()
    assert "notifications_event_unique" in sql
    assert "unique nulls not distinct" in sql
    assert "submission_approved" in sql and "withdrawal_rejected" in sql
    assert "on delete set null" in sql
    assert "delete from" not in sql.lower()


@pytest.mark.asyncio
@pytest.mark.parametrize("allow", [True, False])
async def test_rejection_includes_only_recipient_choice(allow: bool) -> None:
    from datetime import UTC, datetime
    from unittest.mock import patch
    from src.interface.api.routes.notifications import list_notifications

    session = AsyncMock(spec=AsyncSession)
    row = MagicMock(notification_id=uuid4(), event_type="submission_rejected", actor_user_id=uuid4(),
                    actor_name="Reviewer", avatar_object_path=None, work_id=uuid4(), work_title="Art",
                    created_at=datetime.now(UTC), read_at=None, exhibition_id=uuid4(), submission_id=uuid4(),
                    exhibition_name="Show", decision_reason="Theme")
    row.get.side_effect = {"allow_resubmission": allow}.get
    result = MagicMock()
    result.mappings.return_value.all.return_value = [row]
    session.execute.return_value = result
    session.scalar.return_value = 1
    with patch("src.infrastructure.integrations.avatar_storage.avatar_storage_for"):
        feed = await list_notifications(MagicMock(user_id=uuid4()), cast(AsyncSession, session), MagicMock(), 20, 0)
    assert feed.items[0].allow_resubmission is allow
    sql = str(session.execute.call_args.args[0])
    assert "s.user_id=n.recipient_user_id" in sql and "n.event_type='submission_rejected'" in sql
