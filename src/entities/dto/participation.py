from dataclasses import dataclass
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ParticipationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["status", "send", "verify"]
    source_id: UUID | None = None
    code: str | None = Field(default=None, pattern=r"^[0-9]{6}$")

    @model_validator(mode="after")
    def check_code(self) -> "ParticipationRequest":
        if (self.action == "verify") != (self.code is not None):
            raise ValueError("A code is required only for verification.")
        return self


class ParticipationResult(BaseModel):
    exhibition_name: str
    verified: bool
    masked_email: str
    expires_in_seconds: int = 0
    resend_after_seconds: int = 0


@dataclass(frozen=True)
class ParticipationState:
    email: str
    fingerprint: bytes
    name: str
    exhibition: str
    verified: bool
    code_hash: str | None
    remaining: int
    attempts: int


class ParticipationDenied(Exception):
    def __init__(self, reason: str, retry_after: int = 0) -> None:
        self.reason = reason
        self.retry_after = retry_after
        super().__init__(reason)
