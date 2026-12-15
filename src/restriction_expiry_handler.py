"""One short, retry-safe pass. Every stored decision commits before delivery."""
import asyncio
import logging
from typing import Any

from sqlalchemy import text

from src.infrastructure.db.postgres.session import get_session_factory
from src.infrastructure.repositories.restriction_events import deliver_restriction, send_account_notice

logger = logging.getLogger(__name__)


async def _handle() -> dict[str, int]:
    expired = failed = 0
    async with get_session_factory()() as session:
        pending = (await session.execute(text("""
            select id,user_id,scope from inkfig_internal.restriction_history
            where current_block and expires_at<=statement_timestamp()
            order by expires_at,id limit 100
        """))).all()
        for row in pending:
            try:
                event = await session.scalar(text(
                    "select inkfig_internal.expire_restriction(:id)"
                ), {"id": row.id})
                await session.commit()
                if event:
                    expired += 1
                    await deliver_restriction(session, row.user_id, row.scope, event)
            except Exception:
                await session.rollback()
                failed += 1
                logger.error("Restriction expiry failed for event %s", row.id)

        # Also deliver automatic restorations completed by the sign-in path.
        retry = list(await session.scalars(text("""
            select id from inkfig_internal.restriction_history h
            where scope='account' and email_sent_at is null
              and not exists (select 1 from inkfig_internal.restriction_history later
                  where later.user_id=h.user_id and later.scope='account' and later.created_at>h.created_at)
              and coalesce(attempted_at,created_at)<statement_timestamp()-interval '1 minute'
            order by attempted_at nulls first,created_at limit 10
        """)))
        for event in retry:
            try:
                await send_account_notice(session, event)
            except Exception:
                await session.rollback()
                failed += 1
                await session.execute(text("""
                    update inkfig_internal.restriction_history set attempted_at=clock_timestamp() where id=:id
                """), {"id": event})
                await session.commit()
                logger.error("Account notice retry failed for event %s", event)
    if failed:
        raise RuntimeError(f"{failed} restriction operations deferred")
    return {"expired": expired, "retried": len(retry)}


def handler(event: dict[str, Any], context: Any) -> dict[str, int]:
    return asyncio.run(_handle())
