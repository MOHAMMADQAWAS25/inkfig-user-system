from datetime import date
from uuid import UUID, uuid4

import pytest

from src.app.services.settings_service import SettingsService
from src.entities.dto.settings import (
    ChangePasswordRequest,
    ProfileSettingsResponse,
    UpdateProfileSettingsRequest,
    UpdateBackupEmailRequest,
)
from src.entities.enums.college import College
from src.entities.enums.gender import Gender
from src.entities.exceptions.settings import CurrentPasswordInvalidError
from src.infrastructure.security.passwords import Pbkdf2PasswordHasher


class SettingsRepositoryStub:
    def __init__(self) -> None:
        self.user_id = uuid4()
        self.password_hash = Pbkdf2PasswordHasher().hash("old-password")
        self.updated_password_hash: str | None = None
        self.active = True

    async def get_profile(self, user_id: UUID) -> ProfileSettingsResponse:
        return ProfileSettingsResponse(college=College.MEDICINE, email="12345678@students.hebron.edu", full_name="Ink Fig", phone_number="0599123456", gender=Gender.FEMALE, date_of_birth=date(2000, 1, 1), is_active=True)

    async def get_password_hash(self, user_id: UUID) -> str:
        return self.password_hash

    async def update_profile(
        self, user_id: UUID, request: UpdateProfileSettingsRequest
    ) -> ProfileSettingsResponse:
        return ProfileSettingsResponse(college=College.MEDICINE, email="12345678@students.hebron.edu", is_active=True, **request.model_dump())

    async def update_password(self, user_id: UUID, password_hash: str) -> None:
        self.updated_password_hash = password_hash

    async def set_active(self, user_id: UUID, is_active: bool) -> None:
        self.active = is_active

    async def update_backup_email(self, user_id: UUID, email: str | None) -> ProfileSettingsResponse:
        return (await self.get_profile(user_id)).model_copy(update={"backup_email": email})


def test_profile_update_reuses_registration_validation() -> None:
    with pytest.raises(ValueError):
        UpdateProfileSettingsRequest.model_validate(
            {
                "full_name": "Ink Fig",
                "phone_number": "123",
                "gender": "female",
                "date_of_birth": "2000-01-01",
            }
        )


@pytest.mark.asyncio
async def test_password_change_requires_current_password_and_hashes_new_password() -> None:
    repository = SettingsRepositoryStub()
    service = SettingsService(repository, Pbkdf2PasswordHasher())
    with pytest.raises(CurrentPasswordInvalidError):
        await service.change_password(repository.user_id, ChangePasswordRequest(current_password="wrong-pass", password="new-password", password_confirmation="new-password"))
    await service.change_password(repository.user_id, ChangePasswordRequest(current_password="old-password", password="new-password", password_confirmation="new-password"))
    assert repository.updated_password_hash is not None
    assert Pbkdf2PasswordHasher().verify("new-password", repository.updated_password_hash)


@pytest.mark.asyncio
async def test_account_deactivation_is_scoped_to_authenticated_user() -> None:
    repository = SettingsRepositoryStub()
    service = SettingsService(repository, Pbkdf2PasswordHasher())
    await service.deactivate(repository.user_id, "old-password")
    assert repository.active is False


def test_backup_email_normalization_matching_and_optional_removal() -> None:
    request = UpdateBackupEmailRequest(backup_email=" Student@gmail.com ", backup_email_confirmation="student@GMAIL.COM", current_password="old-password")
    assert request.backup_email == "student@gmail.com"
    assert UpdateBackupEmailRequest(backup_email=" ", backup_email_confirmation="", current_password="old-password").backup_email is None
    for address, confirmation in [("student@gmail.com", "another@gmail.com"), ("student@outlook.com", "student@outlook.com"), ("student@gmail.com.evil", "student@gmail.com.evil")]:
        with pytest.raises(ValueError):
            UpdateBackupEmailRequest(backup_email=address, backup_email_confirmation=confirmation, current_password="old-password")


@pytest.mark.asyncio
async def test_backup_mutation_requires_current_password_for_save_and_removal() -> None:
    repository = SettingsRepositoryStub()
    service = SettingsService(repository, Pbkdf2PasswordHasher())
    for address in ["student@gmail.com", None]:
        with pytest.raises(CurrentPasswordInvalidError):
            await service.update_backup_email(repository.user_id, UpdateBackupEmailRequest(backup_email=address, backup_email_confirmation=address, current_password="wrong-pass"))
        updated = await service.update_backup_email(repository.user_id, UpdateBackupEmailRequest(backup_email=address, backup_email_confirmation=address, current_password="old-password"))
        assert updated.backup_email == address
