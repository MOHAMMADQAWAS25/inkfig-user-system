from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, ValidationInfo, field_validator

from src.entities.dto.registration import AccountEmailResponse, RegisterUserRequest
from src.entities.enums.account_status import AccountStatus

SYSTEM_ADMIN_EMAIL = "mohammadqawas25@gmail.com"


def normalize_authentication_email(value: str) -> str:
    normalized = value.strip().lower()
    if normalized == SYSTEM_ADMIN_EMAIL:
        return normalized
    return RegisterUserRequest.validate_hebron_email(value)


class LoginRequest(BaseModel):
    email: str = Field(min_length=1, max_length=254)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return normalize_authentication_email(value)


class AuthenticatedUser(BaseModel):
    user_id: UUID
    email: str
    backup_email: str | None = None
    full_name: str
    password_hash: str
    is_active: bool
    account_status: AccountStatus = AccountStatus.ACTIVE
    email_verified_at: datetime | None
    token_version: int
    role: str = "user"
    permissions: list[str] = []


class TokenResponse(BaseModel):
    show_backup_email_prompt: bool = False
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: UUID
    email: str
    full_name: str
    role: str = "user"
    permissions: list[str] = []


class SessionResponse(AccountEmailResponse):
    show_backup_email_prompt: bool = False
    expires_in: int
    user_id: UUID
    full_name: str
    role: str = "user"
    permissions: list[str] = []


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(min_length=32, max_length=512)


class LogoutRequest(RefreshTokenRequest):
    pass


class PasswordResetRequest(BaseModel):
    email: str = Field(min_length=1, max_length=254)
    destination: Literal["primary", "backup"] | None = None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return normalize_authentication_email(value)


class PasswordResetRequestResponse(BaseModel):
    destination_required: bool = False
    message: str = "If this account is eligible, a reset code will arrive at the selected address."
    expires_in_seconds: int = 600
    resend_after_seconds: int = 60
    hourly_limit_reached: bool = False


class PasswordResetVerifyRequest(PasswordResetRequest):
    code: str = Field(pattern=r"^[0-9]{6}$")


class PasswordResetVerifyResponse(BaseModel):
    reset_token: str
    expires_in_seconds: int


class PasswordResetConfirmRequest(PasswordResetRequest):
    reset_token: str = Field(min_length=32, max_length=512)
    password: str = Field(min_length=8, max_length=128)
    password_confirmation: str = Field(min_length=8, max_length=128)

    @field_validator("password_confirmation")
    @classmethod
    def password_matches(cls, value: str, info: ValidationInfo) -> str:
        if value != info.data.get("password"):
            raise ValueError("Password and password confirmation must match.")
        return value


class PasswordResetChallenge(BaseModel):
    challenge_id: UUID
    user_id: UUID
    email: str
    code_hash: str
    expires_at: datetime
    attempts: int
    max_attempts: int
