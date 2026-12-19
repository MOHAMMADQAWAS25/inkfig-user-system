from src.entities.dto.administration import AccountStateConflict, ManualVerification, VerificationDetails
from src.entities.exceptions.registration import EmailDeliveryError
from src.entities.repositories.administration import VerificationNotice
from uuid import UUID
from src.entities.dto.administration import SetRestriction, UserRestrictions, UserAdministrationPage, UserAdministrationResponse
from src.entities.enums.role import ROLE_RANK, Role
from src.entities.repositories.administration import AdministrationRepository


class AdministrationDeniedError(Exception): pass
class ManagedUserNotFoundError(Exception): pass


class AdministrationService:
    def __init__(self, repository: AdministrationRepository) -> None:
        self._repository = repository

    async def list_users(self, limit: int, cursor: int, query: str = "", role: Role | None = None, is_active: bool | None = None) -> UserAdministrationPage:
        query = query.strip()
        users = await self._repository.list_users(limit + 1, cursor, query, role, is_active)
        total = await self._repository.count_users(query, role, is_active)
        summary = await self._repository.summary()
        return UserAdministrationPage(items=users[:limit], next_cursor=cursor + limit if len(users) > limit else None, total=total, summary=summary)

    async def authorize_profile_edit(self, actor_id: UUID, actor_role: Role, target_id: UUID) -> None:
        await self._authorize_management(actor_id, actor_role, target_id, profile=True)

    async def _authorize_management(self, actor_id: UUID, actor_role: Role, target_id: UUID, *, profile: bool = False) -> None:
        if actor_id == target_id or actor_role in (Role.USER, Role.VIEWER, Role.SUPERVISOR):
            raise AdministrationDeniedError
        manager = self._repository.profile_editor_role if profile else self._repository.status_manager_role
        if await manager(actor_id) != actor_role:
            raise AdministrationDeniedError
        target = await self._repository.get_user(target_id, lock_role=True)
        if target is None:
            raise ManagedUserNotFoundError
        self._assert_can_manage(actor_id, actor_role, target)

    async def verification_details(self, actor_id: UUID, actor_role: Role, target_id: UUID) -> VerificationDetails:
        await self._authorize_management(actor_id, actor_role, target_id)
        details = await self._repository.verification_details(target_id)
        details.can_verify = (
            details.method == "pending" and actor_role == Role.SYSTEM_ADMINISTRATOR
            and await self._repository.verifier_role(actor_id) == actor_role
        )
        return details

    async def verify_signup(
        self, actor_id: UUID, actor_role: Role, target_id: UUID,
        request: ManualVerification, notice: VerificationNotice,
    ) -> VerificationDetails:
        if actor_role != Role.SYSTEM_ADMINISTRATOR or actor_id == target_id:
            raise AdministrationDeniedError
        if await self._repository.verifier_role(actor_id) != actor_role:
            raise AdministrationDeniedError
        target = await self._repository.get_user(target_id, lock_role=True)
        if target is None:
            raise ManagedUserNotFoundError
        self._assert_can_manage(actor_id, actor_role, target)
        if target.account_state != "unverified" or target.is_active or target.email != request.email:
            raise AccountStateConflict
        result = await self._repository.verify_pending(target_id, actor_id, target.email, request.reason)
        # The audit entry and activation have committed. Never retry activation on an SES failure.
        try:
            await notice.send_manual_verification(target.email)
            result.notification_sent = True
        except EmailDeliveryError:
            result.notification_sent = False
        return result

    async def restrictions(self, actor_id: UUID, actor_role: Role, target_id: UUID) -> UserRestrictions:
        await self._authorize_management(actor_id, actor_role, target_id)
        return await self._repository.restrictions(target_id)

    async def set_restriction(self, actor_id: UUID, actor_role: Role, target_id: UUID, request: SetRestriction) -> None:
        await self._authorize_management(actor_id, actor_role, target_id)
        await self._repository.set_restriction(target_id, actor_id, request)

    async def change_role(self, actor_id: UUID, actor_role: Role, target_id: UUID, role: Role) -> UserAdministrationResponse:
        target = await self._required_target(target_id)
        self._assert_can_manage(actor_id, actor_role, target, role)
        await self._repository.set_role(target_id, role, actor_id)
        return (await self._repository.get_user(target_id))  # type: ignore[return-value]

    async def change_status(self, actor_id: UUID, actor_role: Role, target_id: UUID, is_active: bool, reason: str | None, duration_hours: int | None = None) -> UserAdministrationResponse:
        await self._authorize_management(actor_id, actor_role, target_id)
        await self._repository.set_active(target_id, is_active, actor_id, reason, duration_hours)
        return (await self._repository.get_user(target_id))  # type: ignore[return-value]

    async def _required_target(self, user_id: UUID) -> UserAdministrationResponse:
        target = await self._repository.get_user(user_id)
        if target is None: raise ManagedUserNotFoundError
        return target

    @staticmethod
    def _assert_can_manage(actor_id: UUID, actor_role: Role, target: UserAdministrationResponse, new_role: Role | None = None) -> None:
        if actor_role.value.startswith("custom_") and new_role is None:
            if actor_id == target.user_id or target.role != Role.USER:
                raise AdministrationDeniedError
            return
        if actor_role not in (Role.ADMIN, Role.SYSTEM_ADMINISTRATOR) or actor_id == target.user_id:
            raise AdministrationDeniedError
        if new_role == Role.VIEWER:
            raise AdministrationDeniedError
        if actor_role != Role.SYSTEM_ADMINISTRATOR:
            if ROLE_RANK.get(target.role, 80) >= ROLE_RANK[actor_role]: raise AdministrationDeniedError
            if new_role is not None and ROLE_RANK.get(new_role, 80) >= ROLE_RANK[actor_role]: raise AdministrationDeniedError
