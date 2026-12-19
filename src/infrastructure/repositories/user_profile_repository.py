from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.dto.registration import (
    EmailVerificationCreate,
    PendingEmailVerification,
    RegisteredUser,
    UserProfileCreate,
)
from src.entities.enums.gender import Gender
from src.entities.exceptions.registration import (
    EmailAlreadyRegisteredError,
    PhoneAlreadyRegisteredError,
    VerificationNotFoundError,
)
from src.infrastructure.db.postgres.models.user_profile import (
    EmailVerificationCodeModel,
    RefreshTokenModel,
    UserAccountModel,
    UserProfileModel,
)


class SqlAlchemyUserProfileRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_recoverable_legacy_user_id(self, email: str) -> UUID | None:
        statement = select(UserAccountModel.user_id).where(
            UserAccountModel.email == email,
            UserAccountModel.password_hash == "!password-reset-required!",
        )
        return (await self._session.execute(statement)).scalar_one_or_none()

    async def create_pending(
        self, profile: UserProfileCreate, verification: EmailVerificationCreate
    ) -> RegisteredUser:
        model = UserProfileModel(
            user_id=profile.user_id,
            college=profile.college.value,
            email=profile.email,
            full_name=profile.full_name,
            phone_number=profile.phone_number,
            gender=profile.gender.value,
            date_of_birth=profile.date_of_birth,
            is_active=False,
        )
        account_model = UserAccountModel(
            user_id=profile.user_id,
            email=profile.email,
            password_hash=profile.password_hash,
            is_active=False,
        )
        code_model = EmailVerificationCodeModel(
            verification_id=uuid4(),
            user_id=verification.user_id,
            code_hash=verification.code_hash,
            expires_at=verification.expires_at,
            max_attempts=verification.max_attempts,
        )
        try:
            self._session.add(account_model)
            await self._session.flush()
            self._session.add_all([model, code_model])
            await self._session.commit()
            await self._session.refresh(model)
        except IntegrityError as error:
            await self._session.rollback()
            if self._is_unique_violation(error):
                self._raise_registration_conflict(error)
            raise
        return self._to_registered_user(model)

    async def get_pending_verification(
        self, email: str
    ) -> PendingEmailVerification | None:
        statement = (
            select(EmailVerificationCodeModel, UserProfileModel)
            .join(UserProfileModel, UserProfileModel.user_id == EmailVerificationCodeModel.user_id)
            .where(
                UserProfileModel.email == email,
                UserProfileModel.is_active.is_(False),
                UserProfileModel.email_verified_at.is_(None),
                select(UserAccountModel.user_id).where(
                    UserAccountModel.user_id == UserProfileModel.user_id,
                    UserAccountModel.account_status == "active",
                    UserAccountModel.email_verified_at.is_(None),
                    UserAccountModel.is_active.is_(False),
                ).exists(),
                EmailVerificationCodeModel.consumed_at.is_(None),
                EmailVerificationCodeModel.invalidated_at.is_(None),
            )
            .order_by(EmailVerificationCodeModel.sent_at.desc())
            .limit(1)
            .with_for_update()
        )
        row = (await self._session.execute(statement)).first()
        if row is None:
            return None
        code, profile = row
        return PendingEmailVerification(
            verification_id=code.verification_id,
            user_id=code.user_id,
            email=profile.email,
            full_name=profile.full_name,
            code_hash=code.code_hash,
            expires_at=code.expires_at,
            attempts=code.attempts,
            max_attempts=code.max_attempts,
            sent_at=code.sent_at,
        )

    async def record_failed_attempt(self, verification_id: UUID) -> None:
        await self._session.execute(
            update(EmailVerificationCodeModel)
            .where(EmailVerificationCodeModel.verification_id == verification_id)
            .values(attempts=EmailVerificationCodeModel.attempts + 1)
        )
        await self._session.commit()

    @staticmethod
    def _is_unique_violation(error: IntegrityError) -> bool:
        original = error.orig
        cause = getattr(original, "__cause__", None)
        return getattr(original, "sqlstate", None) == "23505" or getattr(cause, "sqlstate", None) == "23505"

    @staticmethod
    def _raise_registration_conflict(error: IntegrityError) -> None:
        original = error.orig
        cause = getattr(original, "__cause__", None)
        constraint = getattr(original, "constraint_name", None) or getattr(cause, "constraint_name", None) or ""
        if constraint == "user_profiles_phone_number_unique_idx":
            raise PhoneAlreadyRegisteredError from error
        raise EmailAlreadyRegisteredError from error

    async def activate_verified_user(
        self, verification_id: UUID, user_id: UUID, verified_at: datetime
    ) -> None:
        consumed = await self._session.scalar(
            update(EmailVerificationCodeModel)
            .where(EmailVerificationCodeModel.verification_id == verification_id,
                   EmailVerificationCodeModel.user_id == user_id,
                   EmailVerificationCodeModel.invalidated_at.is_(None),
                   EmailVerificationCodeModel.consumed_at.is_(None))
            .values(consumed_at=verified_at).returning(EmailVerificationCodeModel.user_id)
        )
        if consumed is None:
            raise VerificationNotFoundError
        await self._session.execute(
            update(UserAccountModel)
            .where(UserAccountModel.user_id == user_id)
            .values(is_active=True, email_verified_at=verified_at, updated_at=verified_at)
        )
        await self._session.execute(
            update(UserProfileModel)
            .where(UserProfileModel.user_id == user_id)
            .values(is_active=True, email_verified_at=verified_at, updated_at=verified_at)
        )
        await self._session.commit()

    async def replace_verification(
        self, previous_id: UUID, verification: EmailVerificationCreate
    ) -> None:
        now = datetime.now(verification.expires_at.tzinfo)
        # Reserving a send commits separately. Do not reopen a completed signup.
        replaced = await self._session.scalar(
            update(EmailVerificationCodeModel)
            .where(EmailVerificationCodeModel.verification_id == previous_id,
                   EmailVerificationCodeModel.user_id == verification.user_id,
                   EmailVerificationCodeModel.consumed_at.is_(None),
                   EmailVerificationCodeModel.invalidated_at.is_(None))
            .values(invalidated_at=now).returning(EmailVerificationCodeModel.user_id)
        )
        if replaced is None:
            raise VerificationNotFoundError
        self._session.add(
            EmailVerificationCodeModel(
                verification_id=uuid4(),
                user_id=verification.user_id,
                code_hash=verification.code_hash,
                expires_at=verification.expires_at,
                max_attempts=verification.max_attempts,
            )
        )
        await self._session.commit()

    async def restart_legacy_account(
        self, profile: UserProfileCreate, verification: EmailVerificationCreate
    ) -> None:
        statement = (
            select(UserAccountModel, UserProfileModel)
            .join(UserProfileModel, UserProfileModel.user_id == UserAccountModel.user_id)
            .where(UserAccountModel.email == profile.email)
            .with_for_update()
        )
        row = (await self._session.execute(statement)).first()
        if row is None or row[0].password_hash != "!password-reset-required!":
            await self._session.rollback()
            raise EmailAlreadyRegisteredError
        account, existing_profile = row
        now = datetime.now(verification.expires_at.tzinfo)
        account.password_hash = profile.password_hash
        account.is_active = False
        account.email_verified_at = None
        account.token_version += 1
        account.updated_at = now
        existing_profile.full_name = profile.full_name
        existing_profile.phone_number = profile.phone_number
        existing_profile.gender = profile.gender.value
        existing_profile.date_of_birth = profile.date_of_birth
        existing_profile.is_active = False
        existing_profile.email_verified_at = None
        existing_profile.updated_at = now
        await self._session.execute(
            update(EmailVerificationCodeModel)
            .where(
                EmailVerificationCodeModel.user_id == account.user_id,
                EmailVerificationCodeModel.consumed_at.is_(None),
                EmailVerificationCodeModel.invalidated_at.is_(None),
            )
            .values(invalidated_at=now)
        )
        await self._session.execute(
            update(RefreshTokenModel)
            .where(
                RefreshTokenModel.user_id == account.user_id,
                RefreshTokenModel.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )
        self._session.add(
            EmailVerificationCodeModel(
                verification_id=uuid4(),
                user_id=account.user_id,
                code_hash=verification.code_hash,
                expires_at=verification.expires_at,
                max_attempts=verification.max_attempts,
            )
        )
        try:
            await self._session.commit()
        except IntegrityError as error:
            await self._session.rollback()
            if self._is_unique_violation(error):
                self._raise_registration_conflict(error)
            raise

    @staticmethod
    def _to_registered_user(model: UserProfileModel) -> RegisteredUser:
        return RegisteredUser(
            user_id=model.user_id,
            email=model.email,
            full_name=model.full_name,
            phone_number=model.phone_number,
            gender=Gender(model.gender),
            date_of_birth=model.date_of_birth,
            is_active=model.is_active,
            created_at=model.created_at,
        )
