from dataclasses import dataclass
from collections.abc import Callable, Coroutine
from typing import Annotated, Any
from uuid import UUID
import jwt
from fastapi import Cookie, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from src.infrastructure.db.postgres.session import get_database_session
from src.infrastructure.repositories.session_access import current_access
from src.entities.enums.role import Role
from src.infrastructure.config.settings import Settings, get_settings


@dataclass(frozen=True)
class Principal:
    user_id: UUID
    role: Role
    permissions: frozenset[str]
    version: int = 0


async def access_session(session: Annotated[AsyncSession, Depends(get_database_session)]) -> AsyncSession:
    return session


async def decode_access(
    settings: Annotated[Settings, Depends(get_settings)],
    access_token: Annotated[str | None, Cookie(alias="inkfig_access")] = None,
) -> tuple[UUID, int]:
    if not access_token:
        raise HTTPException(401, "Authentication is required.")
    try:
        claims = jwt.decode(
            access_token, settings.jwt_secret, algorithms=["HS256"], issuer=settings.jwt_issuer,
            options={"require": ["exp", "sub", "type", "ver"]},
        )
        if claims["type"] != "access" or type(claims["ver"]) is not int:
            raise ValueError
        user_id = UUID(claims["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError, AttributeError) as error:
        raise HTTPException(401, "Invalid or expired access token.") from error

    return user_id, claims["ver"]


async def current_principal(
    credentials: Annotated[tuple[UUID, int], Depends(decode_access)],
    session: Annotated[AsyncSession, Depends(access_session)],
) -> Principal:
    user_id, version = credentials
    access = await current_access(session, user_id, version)
    if access is None:
        raise HTTPException(401, "This session has ended.")
    role, permissions = access
    return Principal(user_id, Role(role), permissions, version)


def require_permission(permission: str) -> Callable[..., Coroutine[Any, Any, Principal]]:
    async def dependency(principal: Annotated[Principal, Depends(current_principal)]) -> Principal:
        allowed = permission in principal.permissions or "system.manage" in principal.permissions
        if permission == "reports.create":
            # A previous token may still include the grant. System management
            # must never implicitly grant the ability to file a report.
            allowed = permission in principal.permissions and principal.role not in (
                Role.ADMIN, Role.SYSTEM_ADMINISTRATOR,
            )
        if not allowed:
            raise HTTPException(403, "You do not have permission to perform this action.")
        return principal
    return dependency
