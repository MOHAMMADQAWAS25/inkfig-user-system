from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy import func, select, text, update
from sqlalchemy.sql import Select
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from src.entities.dto.administration import SetRestriction, UserRestrictions, UserAdministrationResponse, UserAdministrationSummary
from src.entities.enums.role import Role
from src.entities.repositories.profile_avatar import ProfileAvatarStorage
from src.entities.enums.account_status import AccountStatus
from src.infrastructure.db.postgres.models.user_profile import RefreshTokenModel, RolePermissionModel, UserAccountModel, UserProfileModel, UserRoleModel


class SqlAlchemyAdministrationRepository:
    def __init__(self, session: AsyncSession, storage: ProfileAvatarStorage) -> None:
        self._session, self._storage = session, storage

    def _statement(self) -> Select[Any]:
        return select(UserAccountModel, UserProfileModel.full_name, UserRoleModel.role_code, UserProfileModel.avatar_object_path).join(UserProfileModel, UserProfileModel.user_id == UserAccountModel.user_id).join(UserRoleModel, UserRoleModel.user_id == UserAccountModel.user_id)

    def _filtered(self, query: str, role: Role | None, is_active: bool | None) -> Select[Any]:
        statement = self._statement()
        if query.strip():
            # Treat % and _ as literal search characters, not SQL LIKE wildcards.
            statement = statement.where(func.lower(UserProfileModel.full_name + " " + UserAccountModel.email).contains(query.strip().lower(), autoescape=True))
        if role is not None:
            statement = statement.where(UserRoleModel.role_code == role.value)
        if is_active is not None:
            statement = statement.where(UserAccountModel.is_active.is_(is_active))
        return statement

    async def list_users(self, limit: int, offset: int, query: str = "", role: Role | None = None, is_active: bool | None = None) -> list[UserAdministrationResponse]:
        rows = (await self._session.execute(self._filtered(query, role, is_active).order_by(UserAccountModel.created_at.desc(), UserAccountModel.user_id).limit(limit).offset(offset))).all()
        return [self._to_response(*row) for row in rows]

    async def count_users(self, query: str = "", role: Role | None = None, is_active: bool | None = None) -> int:
        return int(await self._session.scalar(select(func.count()).select_from(self._filtered(query, role, is_active).subquery())) or 0)

    async def summary(self) -> UserAdministrationSummary:
        accounts = self._statement().with_only_columns(UserAccountModel.user_id, UserAccountModel.is_active, UserRoleModel.role_code).subquery()
        row = (await self._session.execute(select(
            func.count().label("total"),
            func.count().filter(accounts.c.is_active.is_(True)).label("active"),
            func.count().filter(accounts.c.role_code.in_(["admin", "system_administrator"])).label("administrators"),
        ).select_from(accounts))).mappings().one()
        return UserAdministrationSummary(**row)

    async def profile_editor_role(self, actor_id: UUID) -> Role | None:
        return await self._manager_role(actor_id, "users.profile.edit")

    async def status_manager_role(self, actor_id: UUID) -> Role | None:
        return await self._manager_role(actor_id, "users.status.manage")

    async def _manager_role(self, actor_id: UUID, permission: str) -> Role | None:
        # Keep the actor's current role, grant and active status stable until save.
        role = await self._session.scalar(
            select(UserRoleModel.role_code)
            .join(UserAccountModel, UserAccountModel.user_id == UserRoleModel.user_id)
            .join(RolePermissionModel, RolePermissionModel.role_code == UserRoleModel.role_code)
            .where(
                UserRoleModel.user_id == actor_id,
                UserAccountModel.account_status == AccountStatus.ACTIVE.value,
                UserAccountModel.is_active.is_(True),
                RolePermissionModel.permission_code == permission,
            )
            .with_for_update(read=True)
        )
        return Role(role) if role else None

    async def get_user(self, user_id: UUID, *, lock_role: bool = False) -> UserAdministrationResponse | None:
        statement = self._statement().where(UserAccountModel.user_id == user_id)
        if lock_role:
            statement = statement.with_for_update(read=True, of=UserRoleModel)
        row = (await self._session.execute(statement)).first()
        return None if row is None else self._to_response(*row)

    async def restrictions(self, user_id: UUID) -> UserRestrictions:
        row = (await self._session.execute(text("""
            SELECT a.publishing_blocked, a.participation_blocked, a.reporting_blocked,
                   a.is_active, r.role_code AS role
            FROM user_accounts a JOIN user_roles r USING (user_id)
            WHERE a.user_id=:id
        """), {"id": user_id})).mappings().one()
        return UserRestrictions.model_validate(row)

    async def set_restriction(self, user_id: UUID, actor_id: UUID, request: SetRestriction) -> None:
        statement = (
            "UPDATE user_accounts SET publishing_blocked=:blocked, publishing_updated_by=:actor, "
            "publishing_updated_at=now(), updated_at=now() WHERE user_id=:id"
            if request.scope == "publishing" else
            "UPDATE user_accounts SET participation_blocked=:blocked, participation_updated_by=:actor, "
            "participation_updated_at=now(), updated_at=now() WHERE user_id=:id"
        )
        await self._session.execute(text(statement), {"id": user_id, "actor": actor_id, "blocked": request.blocked})
        await self._session.commit()

    async def set_role(self, user_id: UUID, role: Role, actor_id: UUID) -> None:
        await self._session.execute(update(UserRoleModel).where(UserRoleModel.user_id == user_id).values(role_code=role.value, assigned_by=actor_id, assigned_at=datetime.now(timezone.utc)))
        await self._invalidate_sessions(user_id)

    async def set_active(self, user_id: UUID, is_active: bool) -> None:
        await self._session.execute(update(UserAccountModel).where(UserAccountModel.user_id == user_id).values(is_active=is_active, account_status=AccountStatus.ACTIVE.value if is_active else AccountStatus.ADMIN_SUSPENDED.value, token_version=UserAccountModel.token_version + 1))
        await self._session.execute(update(UserProfileModel).where(UserProfileModel.user_id == user_id).values(is_active=is_active))
        await self._invalidate_sessions(user_id, increment_version=False)

    async def _invalidate_sessions(self, user_id: UUID, increment_version: bool = True) -> None:
        now = datetime.now(timezone.utc)
        if increment_version:
            await self._session.execute(update(UserAccountModel).where(UserAccountModel.user_id == user_id).values(token_version=UserAccountModel.token_version + 1))
        await self._session.execute(update(RefreshTokenModel).where(RefreshTokenModel.user_id == user_id, RefreshTokenModel.revoked_at.is_(None)).values(revoked_at=now))
        await self._session.commit()
    def _to_response(
        self, account: UserAccountModel, full_name: str, role: str, avatar_path: str | None
    ) -> UserAdministrationResponse:
        return UserAdministrationResponse(
            user_id=account.user_id,
            email=account.email,
            full_name=full_name,
            role=Role(role),
            is_active=account.is_active,
            avatar_url=self._storage.public_url(avatar_path) if avatar_path else None,
        )
