import logging
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.config.settings import get_settings
from src.infrastructure.integrations.notification_realtime import publish_notifications_changed, publish_exhibition_counts
from src.infrastructure.integrations.ses_email import SesVerificationEmailGateway

logger = logging.getLogger(__name__)


async def record_restriction(
    session: AsyncSession, target: UUID, actor: UUID, scope: str,
    previous: str, level: str, reason: str | None, duration_hours: int | None = None,
) -> UUID:
    event = await session.scalar(text("""
        insert into inkfig_internal.restriction_history
          (user_id,actor_id,scope,previous_level,new_level,reason,duration_hours)
        values(:target,:actor,:scope,:previous,:level,:reason,:duration) returning id
    """), {"target": target, "actor": actor, "scope": scope, "previous": previous,
           "level": level, "duration": duration_hours, "reason": reason if level != "none" else None})
    if not isinstance(event, UUID):
        raise RuntimeError("Missing restriction event")
    return event


async def deliver_restriction(session: AsyncSession, target: UUID, scope: str, event: UUID) -> None:
    # Notification history is durable before any external delivery.
    try:
        await publish_notifications_changed(session, target)
        if scope in ("participation", "single", "account"):
            await publish_exhibition_counts(session)
    except Exception:
        await session.rollback()
        logger.warning("Restriction saved. Live refresh unavailable.")
    if scope == "account":
        try:
            await send_account_notice(session, event)
        except Exception:
            await session.rollback()
            logger.error("Account status notice pending for event %s", event)


async def send_account_notice(session: AsyncSession, event: UUID) -> None:
    row = (await session.execute(text("""
        select a.email,h.new_level,h.reason,h.duration_hours,h.expires_at from inkfig_internal.restriction_history h
        join user_accounts a on a.user_id=h.user_id
        where h.id=:id and h.scope='account' and h.email_sent_at is null
          and ((h.current_block and not a.is_active) or (h.new_level='none' and a.is_active))
          and not exists (select 1 from inkfig_internal.restriction_history later
               where later.user_id=h.user_id and later.scope='account' and later.created_at>h.created_at)
        for update of h skip locked
    """), {"id": event})).first()
    if row:
        settings = get_settings()
        sender = SesVerificationEmailGateway(settings.email_sender_email, settings.email_sender_name)
        await sender.send_account_status(row.email, row.new_level == "none", row.reason, row.duration_hours, row.expires_at)
        await session.execute(text("""
            update inkfig_internal.restriction_history set email_sent_at=clock_timestamp() where id=:id
        """), {"id": event})
    else:
        await session.execute(text("""
            update inkfig_internal.restriction_history set attempted_at=clock_timestamp()
            where id=:id and email_sent_at is null
        """), {"id": event})
    await session.commit()


async def same_duration(session: AsyncSession, target: UUID, scope: str, hours: int | None) -> bool:
    return bool(await session.scalar(text("""
        select coalesce((select duration_hours is not distinct from cast(:hours as integer)
          and coalesce(expires_at,'infinity')>statement_timestamp()
          from inkfig_internal.restriction_history
          where user_id=:target and current_block and scope=:scope and exhibition_id is null),
          cast(:hours as integer) is null)
    """), {"target": target, "scope": scope, "hours": hours}))
