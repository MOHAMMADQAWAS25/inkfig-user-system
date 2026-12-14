from datetime import date
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from src.entities.dto.settings import UpdateProfileSettingsRequest
from src.entities.enums.gender import Gender
from src.entities.enums.role import Role


class UserRestrictions(BaseModel):
    publishing_blocked: bool
    participation_blocked: bool
    reporting_blocked: bool
    is_active: bool
    role: Role


class SetRestriction(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    scope: Literal["publishing", "participation"]
    blocked: bool


class ManagedProfileUpdate(UpdateProfileSettingsRequest):
    model_config = ConfigDict(extra="forbid")


class ManagedProfile(BaseModel):
    full_name: str
    phone_number: str
    gender: Gender
    date_of_birth: date


class UserAdministrationResponse(BaseModel):
    user_id: UUID
    email: str
    full_name: str
    role: Role
    is_active: bool
    avatar_url: str | None = None


class UserAdministrationSummary(BaseModel):
    total: int = 0
    active: int = 0
    administrators: int = 0


class UserAdministrationPage(BaseModel):
    items: list[UserAdministrationResponse]
    next_cursor: int | None = None
    total: int = 0
    summary: UserAdministrationSummary = Field(default_factory=UserAdministrationSummary)


class ChangeRoleRequest(BaseModel):
    role: Role


class ChangeStatusRequest(BaseModel):
    is_active: bool
