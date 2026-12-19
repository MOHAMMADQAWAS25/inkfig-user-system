from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.dto.administration import ManagedProfileUpdate
from src.entities.dto.settings import UpdateProfileSettingsRequest
from src.entities.enums.college import College
from src.infrastructure.db.postgres.models.user_profile import UserProfileModel
from src.infrastructure.repositories.settings_repository import SqlAlchemySettingsRepository


def test_college_constraint_covers_all_choices_and_no_permanent_default() -> None:
    sql = (Path(__file__).parents[1] / "migrations" / "20261219_035_profile_college.sql").read_text()
    assert "not null default 'information-technology'" in sql
    assert "alter column college drop default" in sql
    assert len(College) == 13
    assert all(f"'{college}'" in sql.split("check (college in (")[1] for college in College)


@pytest.mark.asyncio
async def test_only_managed_updates_write_college() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = SqlAlchemySettingsRepository(session)
    fields = dict(full_name="Test Artist", gender="male", phone_number="0591234567",
                  date_of_birth=date(2000, 1, 1))
    profile = UserProfileModel(user_id=uuid4(), email="artist@hebron.edu", college="medicine", **fields)
    locked = Mock()
    locked.scalar_one_or_none.return_value = profile
    saved = Mock()
    saved.first.return_value = (profile, True, None)
    session.execute.side_effect = [locked, saved, locked, saved]
    admin = ManagedProfileUpdate.model_validate({**fields, "college": "nursing"})
    assert (await repository.update_profile(profile.user_id, admin)).college == College.NURSING
    own = UpdateProfileSettingsRequest.model_validate({**fields, "full_name": "New Name"})
    result = await repository.update_profile(profile.user_id, own)
    assert result.full_name == "New Name"
    assert result.college == College.NURSING
