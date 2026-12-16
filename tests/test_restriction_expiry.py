import os
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest
from pydantic import ValidationError
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from src.entities.exceptions.authentication import InvalidCredentialsError
from src.infrastructure.repositories.settings_repository import SqlAlchemySettingsRepository
from src.infrastructure.repositories.session_access import current_access
from src.entities.dto.administration import AccountStateConflict, ChangeStatusRequest, ReportingRestriction, SetRestriction
from src.entities.enums.role import Role
from src.infrastructure.repositories import administration_repository as admin
from src.infrastructure.repositories.authentication_repository import SqlAlchemyAuthenticationRepository
from src.interface.api.routes import reports
from src.interface.dependencies.authorization import Principal


@pytest.mark.parametrize("hours", [None, 1, 24, 168, 720])
def test_presets(hours: int | None) -> None:
    payload = {"reason": "Policy violation", "duration_hours": hours}
    assert ReportingRestriction.model_validate(dict(payload, blocked=True)).duration_hours == hours
    assert ChangeStatusRequest.model_validate(dict(payload, is_active=False)).duration_hours == hours
    assert SetRestriction.model_validate(dict(payload, scope="participation", level="full", blocked=True)).duration_hours == hours


@pytest.mark.parametrize("hours", [-1, 0, 3, 9999, "24"])
def test_reject_invalid_duration(hours: object) -> None:
    with pytest.raises(ValidationError):
        ReportingRestriction.model_validate(dict(blocked=True, reason="Policy", duration_hours=hours))
    with pytest.raises(ValidationError):
        ChangeStatusRequest(is_active=True, duration_hours=1)


@pytest.mark.asyncio
@pytest.mark.parametrize("status", ["unverified", "self_deactivated"])
@pytest.mark.parametrize("activate", [True, False])
async def test_admin_status_cannot_override_owner_or_signup(status: str, activate: bool) -> None:
    session = AsyncMock(spec=AsyncSession)
    row = Mock()
    row.one.return_value = (False, "active", None) if status == "unverified" else (False, status, object())
    session.execute.return_value = row
    with pytest.raises(AccountStateConflict):
        await admin.SqlAlchemyAdministrationRepository(session, Mock()).set_active(
            uuid4(), activate, uuid4(), None if activate else "Policy"
        )
    session.execute.assert_awaited_once()
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_failed_reactivation_never_reactivates_profile() -> None:
    session = AsyncMock(spec=AsyncSession)
    session.scalar.return_value = None
    with pytest.raises(InvalidCredentialsError):
        await SqlAlchemyAuthenticationRepository(session).reactivate_self_deactivated(uuid4())
    session.execute.assert_not_awaited()
    session.commit.assert_not_awaited()


class RollbackSession(AsyncSession):
    async def commit(self) -> None:
        await self.flush()


@pytest.mark.asyncio
@pytest.mark.skipif(os.environ.get("INKFIG_RESTRICTION_TEST") != "1", reason="Opt-in rollback integration test")
async def test_expiry_for_accounts_reports_publication_and_global_participation(monkeypatch: pytest.MonkeyPatch) -> None:
    engine = create_async_engine(os.environ["DATABASE_URL"], hide_parameters=True)
    for target in (admin, reports):
        monkeypatch.setattr(target, "deliver_restriction", AsyncMock())
    monkeypatch.setattr(reports, "notify_report_managers", AsyncMock())
    uid, actor = uuid4(), uuid4()
    try:
        async with engine.connect() as connection:
            tx = await connection.begin()
            try:
                async with RollbackSession(bind=connection, expire_on_commit=False) as session:
                    for person, role in [(actor,"admin"),(uid,"user")]:
                        fixture = dict(id=person, role=role, email=f"exhibition-test-{person.hex}@hebron.edu",
                                       phone=str(person.int % 10**10).zfill(10))
                        await session.execute(text("""insert into user_accounts(user_id,email,password_hash,is_active,email_verified_at)
                            values(:id,:email,'disabled',true,now())"""), fixture)
                        await session.execute(text("""insert into user_profiles(user_id,email,full_name,phone_number,gender,date_of_birth)
                            values(:id,:email,'Synthetic user',:phone,'male','2000-01-01')"""), fixture)
                        await session.execute(text("""insert into user_roles(user_id,role_code) values(:id,:role)
                            on conflict(user_id) do update set role_code=excluded.role_code"""), fixture)
                    repo = admin.SqlAlchemyAdministrationRepository(session, Mock())
                    await repo.set_restriction(uid,actor,SetRestriction(scope="publishing",blocked=True,reason="Policy",duration_hours=1))
                    await repo.set_restriction(uid,actor,SetRestriction(scope="participation",level="full",blocked=True,reason="Policy",duration_hours=24))
                    await reports.restrict_reporter(uid, ReportingRestriction(blocked=True,reason="Policy",duration_hours=720),
                        Principal(actor,Role.ADMIN,frozenset({"reports.manage"})),session)
                    assert await reports._reporting_blocked(session,uid)
                    version = await session.scalar(text("select token_version from user_accounts where user_id=:id"), {"id":uid})
                    assert isinstance(version, int) and await current_access(session, uid, version)
                    await repo.set_active(uid,False,actor,"Policy",168)
                    assert not await current_access(session, uid, version)
                    assert await SqlAlchemySettingsRepository(session).get_password_hash(uid) is None
                    assert (await repo.restrictions(uid)).account_state == "admin_suspended"
                    state = await repo.restrictions(uid)
                    assert not state.is_active and state.participation_full and state.publishing_blocked and state.reporting_blocked
                    assert len(state.deadlines)==4
                    await session.execute(text("""update inkfig_internal.restriction_history set expires_at=now()-interval '1 second'
                        where user_id=:user and current_block"""),{"user":uid})
                    user = await SqlAlchemyAuthenticationRepository(session).find_user_by_email(f"exhibition-test-{uid.hex}@hebron.edu")
                    assert user and user.is_active
                    assert not await current_access(session, uid, version)
                    assert await current_access(session, uid, user.token_version)
                    assert (await repo.restrictions(uid)).account_state == "active"
                    assert not await reports._reporting_blocked(session,uid)
                    expired = await repo.restrictions(uid)
                    assert not expired.publishing_blocked and not expired.participation_blocked
                    assert not expired.participation_full and expired.participation_reason is None
                    ids = list(await session.scalars(text("""select id from inkfig_internal.restriction_history
                        where user_id=:user and current_block"""),{"user":uid}))
                    assert len(ids)==3
                    for event in ids:
                        for should_change in (True,False):
                            result = await session.scalar(text("select inkfig_internal.expire_restriction(:id)"),{"id":event})
                            assert bool(result) == should_change
                    state = await repo.restrictions(uid)
                    assert state.is_active and not state.participation_full and not state.deadlines
                    assert await session.scalar(text("""select count(*) from notifications where recipient_user_id=:user
                        and restriction->>'automatic'='true'"""),{"user":uid}) == 4
                    for blocked in (True, False):
                        reason = "Policy" if blocked else None
                        await reports.restrict_reporter(uid, ReportingRestriction(blocked=blocked, reason=reason),
                            Principal(actor,Role.ADMIN,frozenset({"reports.manage"})),session)
                        assert await reports._reporting_blocked(session, uid) is blocked
                        assert await current_access(session, uid, user.token_version)
                    await repo.set_active(uid, False, actor, "Policy")
                    await repo.set_active(uid, True, actor, None)
                    assert not await current_access(session, uid, user.token_version)
                    assert await SqlAlchemySettingsRepository(session).get_password_hash(uid) == "disabled"
            finally:
                await tx.rollback()
    finally:
        await engine.dispose()
