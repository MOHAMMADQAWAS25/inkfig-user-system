from src.entities.dto.administration import ManualVerification, VerificationDetails
from src.interface.dependencies.email import verification_email
from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from src.app.services.settings_service import SettingsService
from src.entities.dto.administration import ManagedProfile, ManagedProfileUpdate, SetRestriction, UserRestrictions
from src.entities.exceptions.settings import PhoneNumberAlreadyExistsError, ProfileNotFoundError
from src.interface.dependencies.settings import get_settings_service
from sqlalchemy.ext.asyncio import AsyncSession
from src.app.services.administration_service import AdministrationDeniedError, AdministrationService, ManagedUserNotFoundError
from src.entities.dto.administration import AccountStateConflict, ChangeRoleRequest, ChangeStatusRequest, UserAdministrationPage, UserAdministrationResponse
from src.infrastructure.config.settings import Settings, get_settings
from src.infrastructure.db.postgres.session import get_database_session
from src.infrastructure.integrations.avatar_storage import avatar_storage_for
from src.infrastructure.repositories.administration_repository import SqlAlchemyAdministrationRepository
from src.interface.dependencies.authorization import Principal, current_principal, require_permission
from src.entities.enums.role import Role

router = APIRouter(prefix="/admin/users", tags=["administration"])

def service(
    session: Annotated[AsyncSession, Depends(get_database_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AdministrationService:
    storage = avatar_storage_for(settings)
    return AdministrationService(SqlAlchemyAdministrationRepository(session, storage))

@router.get("", response_model=UserAdministrationPage)
async def list_users(app: Annotated[AdministrationService, Depends(service)], _: Annotated[Principal, Depends(require_permission("users.read"))], limit: int = Query(50, ge=1, le=100), cursor: int = Query(0, ge=0, le=100_000), query: str = Query("", max_length=60), role: Role | None = None, is_active: bool | None = None) -> UserAdministrationPage:
    query = query.strip()
    return await app.list_users(limit, cursor, query, role, is_active)

StatusManager = Annotated[Principal, Depends(require_permission("users.status.manage"))]


@router.get("/{user_id}/verification")
async def verification_details(
    user_id: UUID, actor: Annotated[Principal, Depends(current_principal)],
    app: Annotated[AdministrationService, Depends(service)], response: Response,
) -> VerificationDetails:
    if actor.permissions.isdisjoint({"users.verify", "users.status.manage"}):
        raise HTTPException(403, "You cannot view verification for this account.")
    response.headers["Cache-Control"] = "private, no-store"
    try:
        return await app.verification_details(actor.user_id, actor.role, user_id)
    except ManagedUserNotFoundError as error:
        raise HTTPException(404, "User not found.") from error
    except AdministrationDeniedError as error:
        raise HTTPException(403, "You cannot view verification for this account.") from error


@router.post("/{user_id}/verification")
async def verify_signup(
    user_id: UUID, request: ManualVerification,
    actor: Annotated[Principal, Depends(require_permission("users.verify"))],
    app: Annotated[AdministrationService, Depends(service)],
    settings: Annotated[Settings, Depends(get_settings)], response: Response,
) -> VerificationDetails:
    response.headers["Cache-Control"] = "private, no-store"
    try:
        return await app.verify_signup(actor.user_id, actor.role, user_id, request, verification_email(settings))
    except ManagedUserNotFoundError as error:
        raise HTTPException(404, "User not found.") from error
    except AdministrationDeniedError as error:
        raise HTTPException(403, "You cannot verify this account.") from error
    except AccountStateConflict as error:
        raise HTTPException(409, "This signup is no longer eligible for verification.") from error


@router.get("/{user_id}/restrictions")
async def get_restrictions(
    user_id: UUID, actor: StatusManager, app: Annotated[AdministrationService, Depends(service)], response: Response,
) -> UserRestrictions:
    response.headers["Cache-Control"] = "private, no-store"
    try:
        return await app.restrictions(actor.user_id, actor.role, user_id)
    except ManagedUserNotFoundError as error:
        raise HTTPException(404, "User not found.") from error
    except AdministrationDeniedError as error:
        raise HTTPException(403, "You cannot manage restrictions for this account.") from error


@router.put("/{user_id}/restrictions", status_code=204)
async def set_restriction(
    user_id: UUID, request: SetRestriction, actor: StatusManager, app: Annotated[AdministrationService, Depends(service)],
) -> Response:
    try:
        await app.set_restriction(actor.user_id, actor.role, user_id, request)
    except ManagedUserNotFoundError as error:
        raise HTTPException(404, "User not found.") from error
    except AdministrationDeniedError as error:
        raise HTTPException(403, "You cannot manage restrictions for this account.") from error
    return Response(status_code=204)


async def editable_profile_id(
    user_id: UUID,
    actor: Annotated[Principal, Depends(require_permission("users.profile.edit"))],
    app: Annotated[AdministrationService, Depends(service)],
    response: Response,
) -> UUID:
    response.headers["Cache-Control"] = "private, no-store"
    try:
        await app.authorize_profile_edit(actor.user_id, actor.role, user_id)
    except ManagedUserNotFoundError as error:
        raise HTTPException(404, "User not found.") from error
    except AdministrationDeniedError as error:
        raise HTTPException(403, "You cannot edit this profile.") from error
    return user_id


@router.get("/{user_id}/profile")
async def get_managed_profile(
    target: Annotated[UUID, Depends(editable_profile_id)],
    profiles: Annotated[SettingsService, Depends(get_settings_service)],
) -> ManagedProfile:
    try:
        profile = await profiles.get_profile(target)
    except ProfileNotFoundError as error:
        raise HTTPException(404, "Profile not found.") from error
    return ManagedProfile.model_validate(profile, from_attributes=True)


@router.put("/{user_id}/profile")
async def update_managed_profile(
    request: ManagedProfileUpdate,
    target: Annotated[UUID, Depends(editable_profile_id)],
    profiles: Annotated[SettingsService, Depends(get_settings_service)],
) -> ManagedProfile:
    try:
        profile = await profiles.update_profile(target, request)
    except ProfileNotFoundError as error:
        raise HTTPException(404, "Profile not found.") from error
    except PhoneNumberAlreadyExistsError as error:
        raise HTTPException(409, "An account with this phone number already exists.") from error
    return ManagedProfile.model_validate(profile, from_attributes=True)


@router.patch("/{user_id}/role", response_model=UserAdministrationResponse)
async def change_role(user_id: UUID, request: ChangeRoleRequest, app: Annotated[AdministrationService, Depends(service)], actor: Annotated[Principal, Depends(require_permission("users.role.manage"))]) -> UserAdministrationResponse:
    try: return await app.change_role(actor.user_id, actor.role, user_id, request.role)
    except ManagedUserNotFoundError as error: raise HTTPException(404, "User not found.") from error
    except AdministrationDeniedError as error: raise HTTPException(403, "You cannot assign or manage this role.") from error

@router.patch("/{user_id}/status", response_model=UserAdministrationResponse)
async def change_status(user_id: UUID, request: ChangeStatusRequest, app: Annotated[AdministrationService, Depends(service)], actor: Annotated[Principal, Depends(require_permission("users.status.manage"))]) -> UserAdministrationResponse:
    try: return await app.change_status(actor.user_id, actor.role, user_id, request.is_active, request.reason, request.duration_hours)
    except AccountStateConflict as error:
        raise HTTPException(409, "The account is awaiting verification or was deactivated by its owner.") from error
    except ManagedUserNotFoundError as error: raise HTTPException(404, "User not found.") from error
    except AdministrationDeniedError as error: raise HTTPException(403, "You cannot manage this account.") from error
