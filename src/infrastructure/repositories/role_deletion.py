from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.enums.role import is_custom_role


class MembershipChanged(Exception):
    pass


async def remove_custom_role(db: AsyncSession, code: str, actor: UUID, affected: int) -> list[str] | None:
    """Called under the role assignment lock. The caller commits before sending access events."""
    if not is_custom_role(code):
        raise ValueError("Built-in roles cannot be deleted.")
    params = {"code": code, "actor": actor}
    name = await db.scalar(text("select name from public.roles where code=:code for update"), params)
    if name is None:
        return None
    ids = list(await db.scalars(text("""
        select c.connection_id from public.websocket_connections c
        join public.user_roles r using(user_id) where r.role_code=:code
    """), params))
    count = await db.scalar(text("""
        with moved as (
            update public.user_roles set role_code='user',assigned_at=now(),assigned_by=:actor
            where role_code=:code returning user_id
        ), logged as (
            insert into inkfig_internal.role_changes(actor_id,role_code,action,target_id,previous_role,affected_users)
            select :actor,'user','assigned',user_id,:code,1 from moved returning id
        )
        select count(*) from logged
    """), params)
    if count != affected:
        raise MembershipChanged
    await db.execute(text("""
        insert into inkfig_internal.role_changes(actor_id,role_code,action,affected_users,deleted_role_name)
        values(:actor,:code,'deleted',:count,:name)
    """), {**params, "count": count, "name": name})
    # Only the deleted role's permission links cascade. Accounts and audit entries remain.
    await db.execute(text("delete from public.roles where code=:code"), params)
    return ids
