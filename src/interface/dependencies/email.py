from src.infrastructure.config.settings import Settings
from src.infrastructure.integrations.brevo_email import BrevoVerificationEmailGateway
from src.infrastructure.integrations.ses_email import SesVerificationEmailGateway


def verification_email(settings: Settings) -> SesVerificationEmailGateway | BrevoVerificationEmailGateway:
    if settings.email_provider == "ses":
        return SesVerificationEmailGateway(settings.brevo_sender_email, settings.brevo_sender_name)
    return BrevoVerificationEmailGateway(
        settings.brevo_api_key, settings.brevo_sender_email,
        settings.brevo_sender_name, settings.brevo_verify_email_template_id,
    )
