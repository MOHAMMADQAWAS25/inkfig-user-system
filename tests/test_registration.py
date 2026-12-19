from datetime import date, datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from src.app.services.registration_service import RegistrationService
from src.entities.dto.registration import (
    EmailVerificationCreate,
    PendingEmailVerification,
    RegisteredUser,
    RegisterUserRequest,
    UserProfileCreate,
)
from src.entities.dto.email_code_rate_limit import EmailCodeRateDecision
from src.entities.exceptions.email_code_rate_limit import EmailCodeRateLimitExceededError
from src.entities.enums.gender import Gender
from src.entities.exceptions.registration import (
    VerificationCodeExpiredError,
    VerificationCodeInvalidError,
    VerificationNotFoundError,
)


def registration_request(**overrides: object) -> RegisterUserRequest:
    values: dict[str, object] = {
        "email": "12345678@students.hebron.edu",
        "full_name": "Student Name",
        "phone_number": "0599123456",
        "college": "medicine",
        "gender": "female",
        "date_of_birth": "2002-05-17",
        "password": "correct-password",
        "password_confirmation": "correct-password",
    }
    values.update(overrides)
    return RegisterUserRequest.model_validate(values)


@pytest.mark.parametrize(
    "email",
    ["12345678@students.hebron.edu", "teacher.name@hebron.edu"],
)
def test_registration_accepts_hebron_email_formats(email: str) -> None:
    assert registration_request(email=email).email == email


@pytest.mark.parametrize(
    "email",
    ["1234567@students.hebron.edu", "123456789@students.hebron.edu", "user@gmail.com"],
)
def test_registration_rejects_non_hebron_email_formats(email: str) -> None:
    with pytest.raises(ValidationError):
        registration_request(email=email)


def test_registration_requires_matching_passwords() -> None:
    with pytest.raises(ValidationError):
        registration_request(password_confirmation="different-password")


@pytest.mark.parametrize(
    "phone_number",
    ["059912345", "05991234567", "+970599123456", "05991abc56"],
)
def test_registration_rejects_phone_numbers_without_exactly_ten_digits(
    phone_number: str,
) -> None:
    with pytest.raises(ValidationError):
        registration_request(phone_number=phone_number)


@pytest.mark.parametrize(
    "field",
    [
        "email",
        "full_name",
        "college",
        "phone_number",
        "gender",
        "date_of_birth",
        "password",
        "password_confirmation",
    ],
)
def test_registration_requires_every_field(field: str) -> None:
    values = registration_request().model_dump()
    values.pop(field)
    with pytest.raises(ValidationError):
        RegisterUserRequest.model_validate(values)


@pytest.mark.parametrize("college", ["", None, "Science", "unlisted"])
def test_signup_rejects_unknown_college(college: object) -> None:
    with pytest.raises(ValidationError):
        registration_request(college=college)


class FakePasswordHasher:
    def hash(self, password: str) -> str:
        return f"hashed:{password}"

    def verify(self, password: str, encoded: str) -> bool:
        return encoded == self.hash(password)


class FakeProfileRepository:
    def __init__(self) -> None:
        self.challenge: PendingEmailVerification | None = None
        self.failed_attempts = 0
        self.college: str | None = None
        self.activated = False
        self.legacy_user_id: UUID | None = None
        self.restarted_legacy = False

    async def get_recoverable_legacy_user_id(self, email: str) -> UUID | None:
        return self.legacy_user_id

    async def create_pending(
        self, profile: UserProfileCreate, verification: EmailVerificationCreate
    ) -> RegisteredUser:
        self.college = profile.college
        self.challenge = PendingEmailVerification(
            verification_id=uuid4(),
            user_id=profile.user_id,
            email=profile.email,
            full_name=profile.full_name,
            code_hash=verification.code_hash,
            expires_at=verification.expires_at,
            attempts=0,
            max_attempts=verification.max_attempts,
            sent_at=datetime.now(timezone.utc),
        )
        return RegisteredUser(
            **profile.model_dump(),
            is_active=False,
            created_at=datetime.now(timezone.utc),
        )

    async def get_pending_verification(self, email: str) -> PendingEmailVerification | None:
        return self.challenge

    async def record_failed_attempt(self, verification_id: UUID) -> None:
        self.failed_attempts += 1

    async def activate_verified_user(
        self, verification_id: UUID, user_id: UUID, verified_at: datetime
    ) -> None:
        self.activated = True

    async def replace_verification(
        self, previous_id: UUID, verification: EmailVerificationCreate
    ) -> None:
        if self.challenge:
            self.challenge = self.challenge.model_copy(
                update={
                    "verification_id": uuid4(),
                    "code_hash": verification.code_hash,
                    "expires_at": verification.expires_at,
                    "attempts": 0,
                    "sent_at": datetime.now(timezone.utc),
                }
            )

    async def restart_legacy_account(
        self, profile: UserProfileCreate, verification: EmailVerificationCreate
    ) -> None:
        self.restarted_legacy = True
        await self.create_pending(profile, verification)


class FailingProfileRepository:
    async def get_recoverable_legacy_user_id(self, email: str) -> UUID | None:
        return None

    async def create_pending(
        self, profile: UserProfileCreate, verification: EmailVerificationCreate
    ) -> RegisteredUser:
        raise RuntimeError("database failure")

    async def get_pending_verification(self, email: str) -> PendingEmailVerification | None:
        return None

    async def record_failed_attempt(self, verification_id: UUID) -> None:
        return None

    async def activate_verified_user(
        self, verification_id: UUID, user_id: UUID, verified_at: datetime
    ) -> None:
        return None

    async def replace_verification(
        self, previous_id: UUID, verification: EmailVerificationCreate
    ) -> None:
        return None

    async def restart_legacy_account(
        self, profile: UserProfileCreate, verification: EmailVerificationCreate
    ) -> None:
        return None


class FakeEmailGateway:
    def __init__(self) -> None:
        self.code = ""

    async def send_verification_code(
        self, email: str, full_name: str, code: str, expires_minutes: int
    ) -> None:
        self.code = code


class FakeRateLimitRepository:
    def __init__(self, decisions: list[EmailCodeRateDecision]) -> None:
        self.decisions = decisions
        self.identifiers: list[str] = []

    async def reserve_send(
        self,
        scope: str,
        identifier_hash: str,
        now: datetime,
        cooldown_seconds: int,
        max_sends: int,
        block_seconds: int,
    ) -> EmailCodeRateDecision:
        assert scope == "registration"
        assert len(identifier_hash) == 64
        assert max_sends == 5
        assert block_seconds == 3600
        self.identifiers.append(identifier_hash)
        return self.decisions.pop(0)


@pytest.mark.asyncio
async def test_registration_creates_auth_user_and_profile() -> None:
    repository = FakeProfileRepository()
    email_gateway = FakeEmailGateway()
    service = RegistrationService(repository, email_gateway, FakePasswordHasher(), "test-secret")

    result = await service.register(registration_request())

    assert result.email == "12345678@students.hebron.edu"
    assert result.verification_required is True
    assert repository.challenge is not None
    assert repository.challenge.code_hash != email_gateway.code
    assert len(email_gateway.code) == 6


@pytest.mark.asyncio
async def test_registration_propagates_database_failure() -> None:
    service = RegistrationService(
        FailingProfileRepository(), FakeEmailGateway(), FakePasswordHasher(), "test-secret"
    )

    with pytest.raises(RuntimeError, match="database failure"):
        await service.register(registration_request())

@pytest.mark.asyncio
async def test_registration_resumes_existing_pending_verification() -> None:
    repository = FakeProfileRepository()
    email_gateway = FakeEmailGateway()
    initial_service = RegistrationService(
        repository, email_gateway, FakePasswordHasher(), "test-secret"
    )
    await initial_service.register(registration_request())
    assert repository.challenge is not None
    original_verification_id = repository.challenge.verification_id

    repository.challenge = repository.challenge.model_copy(
        update={"sent_at": datetime(2020, 1, 1, tzinfo=timezone.utc)}
    )
    service = RegistrationService(
        repository,
        email_gateway,
        FakePasswordHasher(),
        "test-secret",
    )

    result = await service.register(registration_request(college="pharmacy"))

    assert repository.college == "medicine"
    assert result.verification_required is True
    assert repository.challenge.verification_id != original_verification_id
    assert repository.challenge.code_hash != email_gateway.code


@pytest.mark.asyncio
async def test_registration_restarts_only_migrated_legacy_account() -> None:
    repository = FakeProfileRepository()
    repository.legacy_user_id = uuid4()
    email_gateway = FakeEmailGateway()
    service = RegistrationService(
        repository, email_gateway, FakePasswordHasher(), "test-secret"
    )

    result = await service.register(registration_request())

    assert result.verification_required is True
    assert repository.restarted_legacy is True
    assert repository.challenge is not None
    assert repository.challenge.user_id == repository.legacy_user_id
    assert len(email_gateway.code) == 6


@pytest.mark.asyncio
async def test_correct_code_confirms_and_activates_account() -> None:
    repository = FakeProfileRepository()
    email_gateway = FakeEmailGateway()
    service = RegistrationService(repository, email_gateway, FakePasswordHasher(), "test-secret")
    await service.register(registration_request())

    result = await service.verify_email(registration_request().email, email_gateway.code)

    assert result.verified is True
    assert repository.activated is True


@pytest.mark.asyncio
async def test_incorrect_code_records_failed_attempt() -> None:
    repository = FakeProfileRepository()
    service = RegistrationService(repository, FakeEmailGateway(), FakePasswordHasher(), "test-secret")
    await service.register(registration_request())

    with pytest.raises(VerificationCodeInvalidError):
        await service.verify_email(registration_request().email, "999999")

    assert repository.failed_attempts == 1


@pytest.mark.asyncio
async def test_expired_code_is_rejected() -> None:
    repository = FakeProfileRepository()
    service = RegistrationService(repository, FakeEmailGateway(), FakePasswordHasher(), "test-secret")
    await service.register(registration_request())
    assert repository.challenge is not None
    repository.challenge = repository.challenge.model_copy(
        update={"expires_at": datetime(2020, 1, 1, tzinfo=timezone.utc)}
    )

    with pytest.raises(VerificationCodeExpiredError):
        await service.verify_email(registration_request().email, "000000")


@pytest.mark.asyncio
async def test_fifth_registration_code_starts_one_hour_lock() -> None:
    repository = FakeProfileRepository()
    rate_limit = FakeRateLimitRepository(
        [
            EmailCodeRateDecision(
                allowed=True,
                retry_after_seconds=3600,
                hourly_limit_reached=True,
            )
        ]
    )
    service = RegistrationService(
        repository,
        FakeEmailGateway(),
        FakePasswordHasher(),
        "test-secret",
        rate_limit_repository=rate_limit,
    )

    response = await service.register(registration_request())

    assert response.hourly_limit_reached is True
    assert response.resend_after_seconds == 3600


@pytest.mark.asyncio
async def test_registration_email_is_not_sent_during_hourly_lock() -> None:
    rate_limit = FakeRateLimitRepository(
        [
            EmailCodeRateDecision(
                allowed=False,
                retry_after_seconds=2400,
                hourly_limit_reached=True,
            )
        ]
    )
    email_gateway = FakeEmailGateway()
    service = RegistrationService(
        FakeProfileRepository(),
        email_gateway,
        FakePasswordHasher(),
        "test-secret",
        rate_limit_repository=rate_limit,
    )

    with pytest.raises(EmailCodeRateLimitExceededError) as error:
        await service.register(registration_request())

    assert error.value.retry_after_seconds == 2400
    assert email_gateway.code == ""

@pytest.mark.parametrize("name", ["ab", " a ", "a" * 61])
def test_registration_rejects_names_outside_new_bounds(name: str) -> None:
    with pytest.raises(ValidationError):
        registration_request(full_name=name)


def test_registration_accepts_name_boundaries() -> None:
    assert registration_request(full_name="abc").full_name == "abc"
    assert registration_request(full_name="a" * 60).full_name == "a" * 60


@pytest.mark.asyncio
async def test_verification_recovery_without_pending_challenge_does_not_consume_signup_quota() -> None:
    repo = FakeProfileRepository()
    gateway = FakeEmailGateway()
    limiter = FakeRateLimitRepository([
        EmailCodeRateDecision(allowed=True, retry_after_seconds=60) for _ in range(3)
    ])
    service = RegistrationService(repo, gateway, FakePasswordHasher(), "test-secret", rate_limit_repository=limiter)
    request = registration_request()
    with pytest.raises(VerificationNotFoundError):
        await service.resend_verification(request.email)
    assert not gateway.code and repo.challenge is None
    with pytest.raises(VerificationCodeInvalidError):
        await service.verify_email(request.email, "123456")
    await service.register(request)
    assert repo.challenge is not None
    repo.challenge.sent_at -= timedelta(minutes=2)
    gateway.code = ""
    response = await service.resend_verification(request.email)
    assert response.email == request.email and response.resend_after_seconds == 60
    assert limiter.identifiers[0] != limiter.identifiers[1] == limiter.identifiers[2]
    assert len(gateway.code) == 6
    await service.verify_email(request.email, gateway.code)
    assert repo.activated


@pytest.mark.parametrize(("address", "expected"), [
    (" 00000001@STUDENTS.HEBRON.EDU ", "student"),
    ("Teacher.Name@Hebron.edu", "teacher"),
    ("12345678@hebron.edu", "teacher"),
    ("a" * 64 + "@hebron.edu", "teacher"),
])
def test_type_comes_from_primary_email(address: str, expected: str) -> None:
    from src.entities.dto.registration import RegisterUserResponse

    request = registration_request(email=address, account_type="student")
    response = RegisterUserResponse(email=request.email, expires_in_seconds=600, resend_after_seconds=60)
    assert response.model_dump()["account_type"] == expected
    assert request.email == address.strip().lower()


@pytest.mark.parametrize("email", [
    "١٢٣٤٥٦٧٨@students.hebron.edu", "12345678@students.hebron.edu.invalid",
    ".name@hebron.edu", "name.@hebron.edu", "a..b@hebron.edu", "a" * 65 + "@hebron.edu",
    "teacher@@hebron.edu", "a b@hebron.edu", "K@hebron.edu",
])
def test_university_email_validation_is_consistent(email: str) -> None:
    from src.entities.dto.authentication import LoginRequest, PasswordResetRequest
    from src.entities.dto.registration import ResendVerificationRequest, VerifyEmailRequest

    with pytest.raises(ValidationError):
        registration_request(email=email)
    with pytest.raises(ValidationError):
        LoginRequest(email=email, password="test-password")
    with pytest.raises(ValidationError):
        PasswordResetRequest(email=email)
    with pytest.raises(ValidationError):
        VerifyEmailRequest(email=email, code="123456")
    with pytest.raises(ValidationError):
        ResendVerificationRequest(email=email)


@pytest.mark.parametrize("email", ["a..b@gmail.com", "a.@gmail.com", ".a@gmail.com"])
def test_invalid_backup_email_dots(email: str) -> None:
    from src.entities.dto.settings import UpdateBackupEmailRequest

    with pytest.raises(ValidationError):
        UpdateBackupEmailRequest(backup_email=email, backup_email_confirmation=email, current_password="test-password")
