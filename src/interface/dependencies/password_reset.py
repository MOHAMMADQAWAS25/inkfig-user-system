from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.services.password_reset_service import PasswordResetService
from src.infrastructure.config.settings import Settings, get_settings
from src.infrastructure.db.postgres.session import get_database_session
from src.interface.dependencies.email import verification_email
from src.infrastructure.repositories.authentication_repository import SqlAlchemyAuthenticationRepository
from src.infrastructure.repositories.password_reset_repository import SqlAlchemyPasswordResetRepository
from src.infrastructure.repositories.email_code_rate_limit_repository import (
    SqlAlchemyEmailCodeRateLimitRepository,
)
from src.infrastructure.security.passwords import Pbkdf2PasswordHasher
from src.interface.api.controllers.password_reset_controller import PasswordResetController


def get_password_reset_service(
    session: Annotated[AsyncSession, Depends(get_database_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> PasswordResetService:
    email_gateway = verification_email(settings)
    return PasswordResetService(
        SqlAlchemyAuthenticationRepository(session),
        SqlAlchemyPasswordResetRepository(session), email_gateway,
        Pbkdf2PasswordHasher(), settings.jwt_secret,
        settings.password_reset_code_ttl_minutes,
        settings.password_reset_max_attempts,
        settings.password_reset_token_ttl_minutes,
        SqlAlchemyEmailCodeRateLimitRepository(session),
        settings.verification_resend_cooldown_seconds,
        settings.email_code_max_sends_per_hour,
        settings.email_code_hourly_block_seconds,
    )


def get_password_reset_controller(
    service: Annotated[PasswordResetService, Depends(get_password_reset_service)],
) -> PasswordResetController:
    return PasswordResetController(service)
