from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.services.participation import ParticipationService
from src.infrastructure.config.settings import Settings, get_settings
from src.infrastructure.db.postgres.session import get_database_session
from src.infrastructure.repositories.email_code_rate_limit_repository import SqlAlchemyEmailCodeRateLimitRepository
from src.infrastructure.repositories.participation import SqlParticipationStore
from src.interface.dependencies.email import verification_email


def participation_service(
    session: Annotated[AsyncSession, Depends(get_database_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> ParticipationService:
    return ParticipationService(
        SqlParticipationStore(session), SqlAlchemyEmailCodeRateLimitRepository(session),
        verification_email(settings), settings.jwt_secret, settings.verification_code_ttl_minutes,
        settings.verification_max_attempts, settings.verification_resend_cooldown_seconds,
        settings.email_code_max_sends_per_hour, settings.email_code_hourly_block_seconds,
    )
