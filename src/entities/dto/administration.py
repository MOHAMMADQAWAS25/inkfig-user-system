from datetime import date, datetime
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from src.entities.dto.registration import AccountEmailResponse
from src.entities.dto.settings import UpdateProfileSettingsRequest
from src.entities.enums.account_status import AccountStatus
from src.entities.enums.college import College
from src.entities.enums.gender import Gender
from src.entities.enums.role import Role


AccountState = AccountStatus | Literal["unverified"]


class AccountStateConflict(Exception):
    """A status change cannot override signup or the owner's deactivation."""


class UserRestrictions(BaseModel):
    can_participate: bool = False
    can_report: bool = False
    account_state: AccountState | None = None
    deadlines: dict[str, datetime | None] = Field(default_factory=dict)
    publishing_blocked: bool
    participation_full: bool = False
    participation_reason: str | None = None
    participation_blocked: bool
    reporting_blocked: bool
    is_active: bool
    role: Role


class RestrictionReason(BaseModel):
    duration_hours: Literal[1, 24, 168, 720] | None = None
    reason: str | None = Field(default=None, max_length=255)

    def validate_reason(self, blocked: bool) -> None:
        if not blocked and self.duration_hours is not None:
            raise ValueError("Unblocking cannot have a duration.")
        if blocked and len((self.reason or "").strip()) < 3:
            raise ValueError("A blocking reason must contain at least 3 characters.")
        self.reason = self.reason.strip() if blocked and self.reason else None


class ReportingRestriction(RestrictionReason):
    blocked: bool = Field(strict=True)

    @model_validator(mode="after")
    def check_reason(self) -> "ReportingRestriction":
        self.validate_reason(self.blocked)
        return self


class SetRestriction(ReportingRestriction):
    model_config = ConfigDict(extra="forbid", strict=True)
    scope: Literal["publishing", "participation"]
    level: Literal["participation", "full"] = "participation"

    @model_validator(mode="after")
    def check_scope(self) -> "SetRestriction":
        if self.scope != "participation" and "level" in self.model_fields_set:
            raise ValueError("Only exhibition restrictions have a level.")
        return self


class ManagedProfileUpdate(UpdateProfileSettingsRequest):
    college: College


class ManagedProfile(BaseModel):
    college: College
    full_name: str
    phone_number: str
    gender: Gender
    date_of_birth: date


class UserAdministrationResponse(AccountEmailResponse):
    account_state: AccountState | None = None
    user_id: UUID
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

    @field_validator("role")
    @classmethod
    def assignable(cls, value: Role) -> Role:
        if value == Role.VIEWER:
            raise ValueError("Viewer cannot be assigned.")
        return value


class ChangeStatusRequest(RestrictionReason):
    is_active: bool = Field(strict=True)

    @model_validator(mode="after")
    def check_reason(self) -> "ChangeStatusRequest":
        self.validate_reason(not self.is_active)
        return self


class ManualVerification(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    reason: str = Field(min_length=3, max_length=255)
    ownership_confirmed: bool = Field(strict=True)
    email: str = Field(min_length=3, max_length=255)

    @model_validator(mode="after")
    def require_proof(self) -> "ManualVerification":
        if not self.ownership_confirmed or "\x00" in self.reason:
            raise ValueError("Confirm email ownership and enter a valid reason.")
        return self


class VerificationDetails(BaseModel):
    method: Literal["pending", "manual", "email", "unknown"]
    verified_at: datetime | None
    verified_by: UUID | None = None
    reviewer_name: str | None = None
    reviewer_avatar: str | None = None
    reason: str | None = None
    can_verify: bool = False
    notification_sent: bool | None = None
