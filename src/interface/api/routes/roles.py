from __future__ import annotations

import asyncio
import logging
from typing import Annotated, Any
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.services.role_policy import DEPENDENCIES, READ_ONLY_ROLES, role_name, validate_change
from src.entities.enums.role import Role, is_custom_role
from src.infrastructure.repositories.role_deletion import MembershipChanged, remove_custom_role
from src.infrastructure.db.postgres.session import get_database_session
from src.infrastructure.integrations.notification_realtime import _publish
from src.interface.dependencies.authorization import Principal, current_principal, require_permission

router = APIRouter(prefix="/admin/roles", tags=["roles"])
DB = Annotated[AsyncSession, Depends(get_database_session)]
Actor = Annotated[Principal, Depends(current_principal)]
logger = logging.getLogger(__name__)


class RoleInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(max_length=80)


class Grants(BaseModel):
    model_config = ConfigDict(extra="forbid")
    permissions: set[str] = Field(max_length=128)
    expected: set[str] = Field(max_length=128)
    affected: int = Field(ge=0, strict=True)


async def owner(actor: Actor, response: Response) -> Principal:
    response.headers["Cache-Control"] = "private, no-store"
    if actor.role != Role.SYSTEM_ADMINISTRATOR:
        raise HTTPException(403, "Only the System Administrator can manage role permissions.")
    return actor


Owner = Annotated[Principal, Depends(owner)]


async def lock_owner(db: AsyncSession, actor: Principal) -> None:
    # Serialize low-frequency policy updates and recheck the caller under a row lock.
    await db.execute(text("select pg_advisory_xact_lock(92419036)"))
    ok = await db.scalar(text("""
        select 1 from public.user_roles r join public.user_accounts a using(user_id)
        where r.user_id=:actor and r.role_code='system_administrator'
        and a.is_active and a.account_status='active' and a.token_version=:version and a.email_verified_at is not null
        for share of r,a
    """), {"actor": actor.user_id, "version": actor.version})
    if not ok:
        raise HTTPException(403, "Access changed.")


@router.get("/access")
async def access(actor: Actor, response: Response) -> dict[str, Any]:
    response.headers["Cache-Control"] = "private, no-store"
    return {"user_id": actor.user_id, "role": actor.role, "permissions": sorted(actor.permissions)}


@router.get("/options")
async def options(db: DB, actor: Annotated[Principal, Depends(require_permission("users.read"))],
                  response: Response) -> list[dict[str, Any]]:
    response.headers["Cache-Control"] = "private, no-store"
    return [dict(r) for r in (await db.execute(text(
        "select code,name from public.roles order by rank"
    ))).mappings()]


async def permissions(db: DB) -> set[str]:
    return set((await db.scalars(text("select code from public.permissions"))).all())


@router.get("")
async def catalog(db: DB, actor: Owner) -> dict[str, Any]:
    available = await permissions(db)
    rows = (await db.execute(text("""
        select r.code,r.name,r.rank,
          (select count(*) from public.user_roles u where u.role_code=r.code) as members,
          array(select permission_code from public.role_permissions p where p.role_code=r.code
                order by permission_code) as grants
        from public.roles r order by r.rank
    """))).mappings()
    codes = sorted(available)
    roles = []
    for row in rows:
        read_only = row["code"] in READ_ONLY_ROLES
        roles.append(dict(row, read_only=read_only, deletable=is_custom_role(row["code"]), locked=codes if read_only else []))
    return {"permissions": codes, "dependencies": DEPENDENCIES, "roles": roles}


@router.post("", status_code=201)
async def create_role(data: RoleInput, db: DB, actor: Owner) -> dict[str, str]:
    try:
        name = role_name(data.name)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    await lock_owner(db, actor)
    code = "custom_" + uuid4().hex
    # Custom roles are peers for authorization. Rank values are unique in the legacy schema.
    rank = await db.scalar(text("""select min(i) from generate_series(41,79) i
        where not exists(select 1 from public.roles where rank=i)"""))
    if rank is None:
        raise HTTPException(409, "No available custom role slots.")
    try:
        await db.execute(text("insert into public.roles(code,name,rank) values(:code,:name,:rank)"),
                         {"code": code, "name": name, "rank": rank})
        await db.execute(text("""insert into inkfig_internal.role_changes(actor_id,role_code,action,affected_users)
                          values(:actor,:code,'created',0)"""), {"actor": actor.user_id, "code": code})
        await db.commit()
    except IntegrityError as error:
        await db.rollback()
        raise HTTPException(409, "This role name is already in use.") from error
    return {"code": code, "name": name}


@router.put("/{code}/permissions")
async def update_grants(code: str, data: Grants, db: DB, actor: Owner) -> dict[str, Any]:
    if code in READ_ONLY_ROLES:
        raise HTTPException(403, "Viewer permissions are read-only.")
    await lock_owner(db, actor)
    if not await db.scalar(text("select 1 from public.roles where code=:code for update"), {"code": code}):
        raise HTTPException(404, "Role not found.")
    current = set((await db.scalars(text(
        "select permission_code from public.role_permissions where role_code=:code for update"
    ), {"code": code})).all())
    count = await db.scalar(text("select count(*) from public.user_roles where role_code=:code"), {"code": code})
    if current != data.expected or count != data.affected:
        raise HTTPException(409, "Role or membership changed. Reload and review again.")
    try:
        validate_change(await permissions(db), data.permissions)
    except ValueError as error:
        raise HTTPException(403, str(error)) from error
    added, removed = sorted(data.permissions - current), sorted(current - data.permissions)
    if not added and not removed:
        return {"changed": False}
    if removed:
        await db.execute(text("""delete from public.role_permissions where role_code=:code
                         and permission_code=any(cast(:removed as text[]))"""), {"code": code, "removed": removed})
    if added:
        await db.execute(text("insert into public.role_permissions(role_code,permission_code) values(:code,:grant)"),
                         [{"code": code, "grant": grant} for grant in added])
    await db.execute(text("""
        insert into inkfig_internal.role_changes(actor_id,role_code,action,added,removed,affected_users)
        values(:actor,:code,'permissions',:added,:removed,:members)
    """), {"actor": actor.user_id, "code": code, "added": added, "removed": removed, "members": count})
    ids = list(await db.scalars(text("""select c.connection_id from public.websocket_connections c
          join public.user_roles u using(user_id) where u.role_code=:code"""), {"code": code}))
    await db.commit()
    await publish_access_change(db, ids)
    return {"changed": True, "affected": count}


async def publish_access_change(db: AsyncSession, ids: list[str]) -> None:
    if ids:
        try:
            async with asyncio.timeout(4):
                await _publish(db, ids, "access.changed")
        except Exception as exc:
            logger.warning("Live access refresh incomplete (%s)", type(exc).__name__)


@router.delete("/{code}")
async def delete_role(code: str, db: DB, actor: Owner, affected: int = Query(ge=0)) -> dict[str, int]:
    if not is_custom_role(code):
        raise HTTPException(403, "Only custom roles can be deleted.")
    await lock_owner(db, actor)
    try:
        ids = await remove_custom_role(db, code, actor.user_id, affected)
        if ids is None:
            raise HTTPException(404, "Role not found.")
        await db.commit()
    except MembershipChanged as error:
        await db.rollback()
        raise HTTPException(409, "Role membership changed. Review the account count again.") from error
    await publish_access_change(db, ids)
    return {"affected": affected}


@router.get("/history")
async def history(db: DB, actor: Owner, before: int | None = Query(None, ge=1)) -> dict[str, Any]:
    rows = (await db.execute(text("""
        select h.id,h.action,h.role_code,h.created_at,h.added,h.removed,h.previous_role,h.affected_users,
               a.full_name as actor, t.full_name as target,
               d.deleted_role_name as role_name, prev.deleted_role_name as previous_role_name
        from inkfig_internal.role_changes h
        left join inkfig_internal.role_changes d on d.role_code=h.role_code and d.action='deleted'
        left join inkfig_internal.role_changes prev on prev.role_code=h.previous_role and prev.action='deleted'
        left join public.user_profiles a on a.user_id=h.actor_id
        left join public.user_profiles t on t.user_id=h.target_id
        where cast(:before as bigint) is null or h.id<:before order by h.id desc limit 31
    """), {"before": before})).mappings().all()
    return {"items": [dict(r) for r in rows[:30]], "next_cursor": rows[29]["id"] if len(rows)>30 else None}
