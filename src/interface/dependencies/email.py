from src.infrastructure.config.settings import Settings
from src.infrastructure.integrations.ses_email import SesVerificationEmailGateway


def verification_email(settings: Settings) -> SesVerificationEmailGateway:
    return SesVerificationEmailGateway(settings.email_sender_email, settings.email_sender_name)
