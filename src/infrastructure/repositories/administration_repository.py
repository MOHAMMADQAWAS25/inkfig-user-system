from src.entities.dto.administration import VerificationDetails
from src.infrastructure.db.postgres.models.user_profile import EmailVerificationCodeModel
from src.infrastructure.repositories.restriction_events import deliver_restriction, record_restriction, same_duration
from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy import func, select, text, update
from sqlalchemy.sql import Select
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from src.infrastructure.integrations.session_revocation import commit_session_revocation
from src.entities.dto.administration import AccountStateConflict, SetRestriction, UserRestrictions, UserAdministrationResponse, UserAdministrationSummary
from src.entities.enums.role import Role, can_manage_role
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

    async def verifier_role(self, actor_id: UUID) -> Role | None:
        return await self._manager_role(actor_id, "users.verify")

    async def verification_details(self, user_id: UUID) -> VerificationDetails:
        row = (await self._session.execute(text("""
            select a.email_verified_at verified_at, m.verified_by, m.reason,
                   p.full_name reviewer_name, p.avatar_object_path,
                   case when a.email_verified_at is null then 'pending'
                        when m.user_id is not null then 'manual'
                        when exists (select 1 from public.email_verification_codes c
                            where c.user_id=a.user_id and c.consumed_at=a.email_verified_at) then 'email'
                        else 'unknown' end as method
            from public.user_accounts a
            left join inkfig_internal.manual_email_verifications m
              on m.user_id=a.user_id and m.verified_at=a.email_verified_at
            left join public.user_profiles p on p.user_id=m.verified_by
            where a.user_id=:id
        """), {"id": user_id})).mappings().one()
        details = VerificationDetails.model_validate(row)
        if row["avatar_object_path"]:
            details.reviewer_avatar = self._storage.public_url(row["avatar_object_path"])
        return details

    async def verify_pending(self, user_id: UUID, actor_id: UUID, email: str, reason: str) -> VerificationDetails:
        # Match the signup lock order. Only a live, unconsumed challenge identifies a pending signup.
        code = EmailVerificationCodeModel
        now = datetime.now(timezone.utc)
        changed = await self._session.scalars(
            update(code).where(code.user_id == user_id, code.invalidated_at.is_(None),
                               code.consumed_at.is_(None)).values(invalidated_at=now).returning(code.verification_id)
        )
        if changed.first() is None:
            raise AccountStateConflict
        for model in (UserAccountModel, UserProfileModel):
            statement = update(model).where(
                model.user_id == user_id, model.email == email,
                model.is_active.is_(False), model.email_verified_at.is_(None),
            ).values(is_active=True, email_verified_at=now, updated_at=now)
            if model is UserAccountModel:
                statement = statement.where(
                    UserAccountModel.account_status == AccountStatus.ACTIVE.value,
                    UserAccountModel.password_hash != "!password-reset-required!",
                ).values(token_version=UserAccountModel.token_version + 1)
            if await self._session.scalar(statement.returning(model.user_id)) is None:
                raise AccountStateConflict
        await self._session.execute(text("""
            insert into inkfig_internal.manual_email_verifications (user_id, verified_by, verified_at, reason)
            values (:target, :actor, :verified, :reason)
        """), {"target": user_id, "actor": actor_id, "verified": now, "reason": reason})
        details = await self.verification_details(user_id)
        await self._session.commit()
        return details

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
            SELECT coalesce((select jsonb_object_agg(h.scope,h.expires_at)
                     from inkfig_internal.restriction_history h where h.user_id=a.user_id
                     and h.current_block and h.scope<>'single'),'{}'::jsonb) deadlines,
                   case when a.email_verified_at is null then 'unverified' else a.account_status end account_state,
                   a.participation_full,a.participation_reason,
                   a.publishing_blocked and coalesce(inkfig_internal.block_until(a.user_id,'publishing'),'infinity')>statement_timestamp() publishing_blocked,
                   a.participation_blocked and coalesce(inkfig_internal.block_until(a.user_id,'participation'),'infinity')>statement_timestamp() participation_blocked,
                   a.reporting_blocked and coalesce(inkfig_internal.block_until(a.user_id,'reporting'),'infinity')>statement_timestamp() reporting_blocked,
                   exists(select 1 from role_permissions rp where rp.role_code=r.role_code
                          and rp.permission_code='exhibitions.participate') as can_participate,
                   exists(select 1 from role_permissions rp where rp.role_code=r.role_code
                          and rp.permission_code='reports.create') as can_report,
                   a.is_active, r.role_code AS role
            FROM user_accounts a JOIN user_roles r USING (user_id)
            WHERE a.user_id=:id
        """), {"id": user_id})).mappings().one()
        restrictions = UserRestrictions.model_validate(row)
        if not restrictions.participation_blocked:
            restrictions.participation_full = False
            restrictions.participation_reason = None
        return restrictions

    async def set_restriction(self, user_id: UUID, actor_id: UUID, request: SetRestriction) -> None:
        current = (await self._session.execute(text("""
            select publishing_blocked, participation_blocked, participation_full
            from user_accounts where user_id=:id for update
        """), {"id": user_id})).one()
        if request.scope == "publishing":
            previous = "blocked" if current.publishing_blocked else "none"
            level = "blocked" if request.blocked else "none"
            statement = """update user_accounts set publishing_blocked=:blocked,
                publishing_updated_by=:actor,publishing_updated_at=now(),updated_at=now() where user_id=:id"""
        else:
            previous = "full" if current.participation_full else "participation" if current.participation_blocked else "none"
            level = request.level if request.blocked else "none"
            statement = """update user_accounts set participation_blocked=:blocked,
                participation_full=:full,participation_reason=:reason,participation_updated_by=:actor,
                participation_updated_at=now(),updated_at=now() where user_id=:id"""
        if level == previous and (level == "none" or await same_duration(self._session, user_id, request.scope, request.duration_hours)):
            return
        await self._session.execute(text(statement), {"id": user_id, "actor": actor_id, "blocked": request.blocked,
            "full": level == "full", "reason": request.reason if request.blocked else None})
        event = await record_restriction(self._session, user_id, actor_id, request.scope, previous, level, request.reason, request.duration_hours)
        await self._session.commit()
        await deliver_restriction(self._session, user_id, request.scope, event)

    async def set_role(self, user_id: UUID, role: Role, actor_id: UUID) -> None:
        # Recheck authority and the target after taking the assignment lock.
        from src.app.services.administration_service import AdministrationDeniedError
        await self._session.execute(text("select pg_advisory_xact_lock(92419036)"))
        actor = await self._manager_role(actor_id, "users.role.manage")
        previous = await self._session.scalar(select(UserRoleModel.role_code).where(
            UserRoleModel.user_id == user_id).with_for_update())
        if (actor_id == user_id or not previous or role == Role.VIEWER
                or actor is None or not can_manage_role(actor, Role(previous))
                or not can_manage_role(actor, role)):
            raise AdministrationDeniedError
        if not await self._session.scalar(text("select 1 from public.roles where code=:code"), {"code": role.value}):
            raise AdministrationDeniedError
        if previous == role.value:
            return
        await self._session.execute(text("""
            insert into inkfig_internal.role_changes(actor_id,role_code,action,target_id,previous_role,affected_users)
            values(:actor,:code,'assigned',:target,:previous,1)
        """), {"actor": actor_id, "code": role.value, "target": user_id, "previous": previous})
        await self._session.execute(update(UserRoleModel).where(UserRoleModel.user_id == user_id).values(role_code=role.value, assigned_by=actor_id, assigned_at=datetime.now(timezone.utc)))
        await self._invalidate_sessions(user_id)

    async def set_active(self, user_id: UUID, is_active: bool, actor: UUID, reason: str | None, duration_hours: int | None = None) -> None:
        current, status, verified = (await self._session.execute(
            select(UserAccountModel.is_active, UserAccountModel.account_status, UserAccountModel.email_verified_at)
            .where(UserAccountModel.user_id == user_id).with_for_update()
        )).one()
        expected = AccountStatus.ACTIVE if current else AccountStatus.ADMIN_SUSPENDED
        if verified is None or status != expected.value:
            raise AccountStateConflict
        if current == is_active and (is_active or await same_duration(self._session, user_id, "account", duration_hours)):
            return
        await self._session.execute(update(UserAccountModel).where(UserAccountModel.user_id == user_id).values(is_active=is_active, account_status=AccountStatus.ACTIVE.value if is_active else AccountStatus.ADMIN_SUSPENDED.value, token_version=UserAccountModel.token_version + 1))
        await self._session.execute(update(UserProfileModel).where(UserProfileModel.user_id == user_id).values(is_active=is_active))
        event = await record_restriction(self._session, user_id, actor, "account",
            "none" if current else "blocked", "none" if is_active else "blocked", reason, duration_hours)
        await self._invalidate_sessions(user_id, increment_version=False)
        await deliver_restriction(self._session, user_id, "account", event)

    async def _invalidate_sessions(self, user_id: UUID, increment_version: bool = True) -> None:
        now = datetime.now(timezone.utc)
        if increment_version:
            await self._session.execute(update(UserAccountModel).where(UserAccountModel.user_id == user_id).values(token_version=UserAccountModel.token_version + 1))
        await self._session.execute(update(RefreshTokenModel).where(RefreshTokenModel.user_id == user_id, RefreshTokenModel.revoked_at.is_(None)).values(revoked_at=now))
        await commit_session_revocation(self._session, user_id)
    def _to_response(
        self, account: UserAccountModel, full_name: str, role: str, avatar_path: str | None
    ) -> UserAdministrationResponse:
        return UserAdministrationResponse(
            user_id=account.user_id,
            email=account.email,
            full_name=full_name,
            role=Role(role),
            is_active=account.is_active,
            account_state=AccountStatus(account.account_status) if account.email_verified_at else "unverified",
            avatar_url=self._storage.public_url(avatar_path) if avatar_path else None,
        )
