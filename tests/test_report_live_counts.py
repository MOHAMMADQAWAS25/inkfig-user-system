from typing import cast
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from session_fixture import signed_access
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.enums.role import Role
from src.infrastructure.config.settings import Settings, get_settings
from src.infrastructure.db.postgres.session import get_database_session
from src.interface.api.routes import reports
from src.interface.dependencies.authorization import Principal


def principal() -> Principal:
    return Principal(uuid4(), Role.ADMIN, frozenset({"reports.manage"}))


def reporter() -> Principal:
    return Principal(uuid4(), Role.USER, frozenset({"reports.create"}))


@pytest.mark.parametrize("role", ["admin", "system_administrator"])
@pytest.mark.parametrize("granted", [False, True])
def test_admin_report_creation_requires_current_database_grant(role: str, granted: bool) -> None:
    app = FastAPI()
    app.include_router(reports.router)
    settings = Settings(jwt_secret="test-only-report-role-permission-key")
    session = AsyncMock(spec=AsyncSession)
    session.scalar.return_value = {"user": 0, "work": 0}
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_database_session] = lambda: session
    permissions = ["reports.manage"]
    if role == "system_administrator":
        permissions.append("system.manage")
    if granted:
        permissions.append("reports.create")
    token = signed_access(app, {"sub": str(uuid4()), "role": role, "permissions": permissions,
                        "iss": settings.jwt_issuer}, settings.jwt_secret)
    with TestClient(app) as client:
        client.cookies.set("inkfig_access", token)
        if granted:
            # signed_access supplies the current database grant independently of the cookie.
            session.scalar.return_value = False
            assert client.get("/reports/eligibility").json()["allowed"] is True
            session.scalar.assert_awaited_once()
            return
        assert client.get("/reports/eligibility").status_code == 403
        for target in ("user", "work"):
            payload = {"target_type": target, "target_user_id": str(uuid4()), "reason_code": "spam"}
            if target == "work":
                payload["target_work_id"] = str(uuid4())
            assert client.post("/reports", json=payload).status_code == 403
        session.scalar.assert_not_awaited()
        session.execute.assert_not_awaited()
        session.commit.assert_not_awaited()
        assert client.get("/reports/pending-count").status_code == 200


@pytest.mark.asyncio
@pytest.mark.parametrize("role", [Role.USER, Role.SUPERVISOR])
async def test_current_role_grant_required_even_with_older_token(role: Role) -> None:
    actor = Principal(uuid4(), role, frozenset({"reports.create"}))
    session = AsyncMock(spec=AsyncSession)
    request = reports.CreateReportRequest(target_type="user", target_user_id=uuid4(), reason_code="spam")
    session.scalar.return_value = None
    with pytest.raises(HTTPException) as denied:
        await reports.create_report(request, actor, session)
    assert denied.value.status_code == 403
    query = str(session.scalar.call_args.args[0])
    assert "role_permissions" in query and "reports.create" in query
    session.execute.assert_not_awaited()
    session.commit.assert_not_awaited()
    session.scalar.return_value = False
    assert (await reports.reporting_eligibility(actor, session)).allowed


@pytest.mark.asyncio
async def test_pending_count_uses_only_pending_summary_query() -> None:
    session = AsyncMock(spec=AsyncSession)
    session.scalar.return_value = {"user": 5, "work": 7}
    result = await reports.pending_report_count(principal(), cast(AsyncSession, session))
    assert result.pending_count == 12
    assert "from content_reports where status='pending'" in str(session.scalar.call_args.args[0])
    session.execute.assert_not_awaited()


@pytest.mark.parametrize("permissions,expected", [(None, 401), ([], 403), (["reports.manage"], 200)])
def test_count_endpoint_requires_report_management(permissions: list[str] | None, expected: int) -> None:
    app = FastAPI()
    app.include_router(reports.router, prefix="/api/v1")
    settings = Settings(jwt_secret="test-only-report-counter-signing-key")
    session = AsyncMock(spec=AsyncSession)
    session.scalar.return_value = {"user": 1, "work": 2}
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_database_session] = lambda: session
    with TestClient(app) as client:
        if permissions is not None:
            token = signed_access(app, {"sub": str(uuid4()), "role": "admin", "permissions": permissions, "iss": settings.jwt_issuer}, settings.jwt_secret)
            client.cookies.set("inkfig_access", token)
        response = client.get("/api/v1/reports/pending-count")
    assert response.status_code == expected
    if expected == 200:
        assert response.json() == {"pending_count": 3, "user": 1, "work": 2}
    else:
        session.scalar.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("target", ["user", "work"])
async def test_blocked_reporter_cannot_submit_either_report_type(target: str) -> None:
    session = AsyncMock(spec=AsyncSession)
    session.scalar.return_value = True
    request = reports.CreateReportRequest.model_validate({"target_type": target, "target_user_id": uuid4(), "target_work_id": uuid4() if target == "work" else None, "reason_code": "spam"})
    with pytest.raises(HTTPException) as error:
        await reports.create_report(request, reporter(), cast(AsyncSession, session))
    assert error.value.status_code == 403
    assert "for update" in str(session.scalar.call_args.args[0])
    session.execute.assert_not_awaited()
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("delivery_fails", [False, True])
async def test_review_commits_before_live_event_and_survives_delivery_failure(monkeypatch: pytest.MonkeyPatch, delivery_fails: bool) -> None:
    session = AsyncMock(spec=AsyncSession)
    result = MagicMock()
    result.scalar_one_or_none.return_value = uuid4()
    session.execute.return_value = result
    async def deliver(_: AsyncSession) -> None:
        session.commit.assert_awaited_once()
        if delivery_fails:
            raise RuntimeError("offline")
    publish = AsyncMock(side_effect=deliver)
    monkeypatch.setattr(reports, "publish_reports_changed", publish)
    response = await reports.review_report(uuid4(), reports.ReviewReportRequest(status="dismissed"), principal(), cast(AsyncSession, session))
    assert response.status_code == 204
    publish.assert_awaited_once()
    assert session.rollback.await_count == int(delivery_fails)


@pytest.mark.asyncio
async def test_missing_report_never_commits_or_sends_event(monkeypatch: pytest.MonkeyPatch) -> None:
    session = AsyncMock(spec=AsyncSession)
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    session.execute.return_value = result
    session.scalar.return_value = None
    publish = AsyncMock()
    monkeypatch.setattr(reports, "publish_reports_changed", publish)
    with pytest.raises(HTTPException) as error:
        await reports.review_report(uuid4(), reports.ReviewReportRequest(status="dismissed"), principal(), cast(AsyncSession, session))
    assert error.value.status_code == 404
    session.commit.assert_not_awaited()
    publish.assert_not_awaited()


@pytest.mark.asyncio
async def test_stale_review_returns_conflict_without_committing() -> None:
    report_id = uuid4()
    session = AsyncMock(spec=AsyncSession)
    session.scalar.return_value = report_id
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    session.execute.return_value = result
    with pytest.raises(HTTPException) as error:
        await reports.review_report(report_id, reports.ReviewReportRequest(status="dismissed"), principal(), session)
    assert error.value.status_code == 409
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_report_suspension_does_not_repeat_for_an_inactive_account(monkeypatch: pytest.MonkeyPatch) -> None:
    session = AsyncMock(spec=AsyncSession)
    session.scalar.side_effect = [uuid4(), False]
    change_status = AsyncMock()
    monkeypatch.setattr(reports, "change_status", change_status)
    actor = principal()
    request = reports.ChangeStatusRequest(is_active=False, reason="Repeated policy violation.")
    with pytest.raises(HTTPException) as error:
        await reports.suspend_report_target(uuid4(), request, actor, actor, session, AsyncMock())
    assert error.value.status_code == 409
    change_status.assert_not_awaited()
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_allowed_creation_event_follows_commit(monkeypatch: pytest.MonkeyPatch) -> None:
    session = AsyncMock(spec=AsyncSession)
    session.execute.return_value = MagicMock()
    session.scalar.side_effect = [False, True]
    async def deliver(_: AsyncSession) -> None:
        session.commit.assert_awaited_once()
    publish = AsyncMock(side_effect=deliver)
    monkeypatch.setattr(reports, "publish_reports_changed", publish)
    request = reports.CreateReportRequest(target_type="user", target_user_id=uuid4(), reason_code="spam")
    response = await reports.create_report(request, reporter(), cast(AsyncSession, session))
    assert response.status_code == 204
    publish.assert_awaited_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("blocked", [False, True])
async def test_eligibility_is_owner_scoped(blocked: bool) -> None:
    session = AsyncMock(spec=AsyncSession)
    session.scalar.return_value = blocked
    actor = reporter()
    result = await reports.reporting_eligibility(actor, cast(AsyncSession, session))
    assert result.allowed is not blocked
    assert session.scalar.call_args.args[1] == {"user_id": actor.user_id}


@pytest.mark.asyncio
@pytest.mark.parametrize("blocked", [False, True])
async def test_admin_can_block_and_restore_reporter_without_deleting_reports(monkeypatch: pytest.MonkeyPatch, blocked: bool) -> None:
    session = AsyncMock(spec=AsyncSession)
    result = MagicMock()
    result.mappings.return_value.first.return_value = {"user_id": uuid4(), "role_code": "user", "can_report": True}
    session.execute.return_value = result
    publish = AsyncMock()
    monkeypatch.setattr(reports, "publish_reports_changed", publish)
    actor = principal()
    target = uuid4()
    result.mappings.return_value.first.return_value["reporting_blocked"] = not blocked
    session.scalar.return_value = uuid4()
    monkeypatch.setattr(reports, "deliver_restriction", AsyncMock())
    response = await reports.restrict_reporter(target, reports.ReportingRestriction(blocked=blocked, reason="Policy violation"), actor, cast(AsyncSession, session))
    assert response.status_code == 204
    sql, parameters = session.execute.call_args.args
    assert "reporting_blocked=:blocked" in str(sql)
    assert "reporting_restriction_updated_by=:actor" in str(sql)
    assert "delete" not in str(sql).lower()
    assert parameters == {"blocked": blocked, "actor": actor.user_id, "user_id": target}
    session.commit.assert_awaited_once()
    publish.assert_awaited_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("role", ["user", "admin", "system_administrator", "viewer", None])
async def test_only_reporting_roles_can_be_blocked(role: str | None) -> None:
    session = AsyncMock(spec=AsyncSession)
    result = MagicMock()
    result.mappings.return_value.first.return_value = {"user_id": uuid4(), "role_code": role, "can_report": False}
    session.execute.return_value = result
    with pytest.raises(HTTPException) as error:
        await reports.restrict_reporter(uuid4(), reports.ReportingRestriction(blocked=True, reason="Policy violation"), principal(), cast(AsyncSession, session))
    assert error.value.status_code == 403
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_duplicate_report_still_returns_conflict(monkeypatch: pytest.MonkeyPatch) -> None:
    from sqlalchemy.exc import IntegrityError
    session = AsyncMock(spec=AsyncSession)
    session.scalar.side_effect = [False, True]
    duplicate = Exception("duplicate")
    setattr(duplicate, "sqlstate", "23505")
    session.execute.side_effect = IntegrityError("insert", {}, duplicate)
    publish = AsyncMock()
    monkeypatch.setattr(reports, "publish_reports_changed", publish)
    with pytest.raises(HTTPException) as error:
        await reports.create_report(reports.CreateReportRequest(target_type="user", target_user_id=uuid4(), reason_code="spam"), reporter(), cast(AsyncSession, session))
    assert error.value.status_code == 409
    session.rollback.assert_awaited_once()
    session.commit.assert_not_awaited()
    publish.assert_not_awaited()


@pytest.mark.parametrize("endpoint,permission", [("eligibility", "reports.create"), ("restriction", "reports.manage")])
@pytest.mark.parametrize("authorized", [False, True])
def test_reporting_restriction_and_eligibility_endpoints_enforce_permissions(endpoint: str, permission: str, authorized: bool) -> None:
    app = FastAPI()
    app.include_router(reports.router, prefix="/api/v1")
    settings = Settings(jwt_secret="test-only-report-restriction-signing-key")
    session = AsyncMock(spec=AsyncSession)
    session.scalar.return_value = endpoint == "restriction"  # same permanent duration on repeat
    result = MagicMock()
    result.mappings.return_value.first.return_value = {"role_code": "user", "reporting_blocked": True, "can_report": True}
    session.execute.return_value = result
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_database_session] = lambda: session
    role = "user" if endpoint == "eligibility" else "admin"
    token = signed_access(app, {"sub": str(uuid4()), "role": role, "permissions": [permission] if authorized else [], "iss": settings.jwt_issuer}, settings.jwt_secret)
    with TestClient(app) as client:
        client.cookies.set("inkfig_access", token)
        if endpoint == "eligibility":
            response = client.get("/api/v1/reports/eligibility")
        else:
            response = client.put(f"/api/v1/reports/reporters/{uuid4()}/restriction", json={"blocked": True, "reason": "Policy violation"})
    assert response.status_code == ((200 if endpoint == "eligibility" else 204) if authorized else 403)
    if not authorized:
        session.scalar.assert_not_awaited()
        session.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_self_restriction_is_rejected_without_query() -> None:
    session = AsyncMock(spec=AsyncSession)
    actor = principal()
    with pytest.raises(HTTPException) as error:
        await reports.restrict_reporter(actor.user_id, reports.ReportingRestriction(blocked=True, reason="Policy violation"), actor, cast(AsyncSession, session))
    assert error.value.status_code == 403
    session.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_missing_reporter_is_not_updated() -> None:
    session = AsyncMock(spec=AsyncSession)
    result = MagicMock()
    result.mappings.return_value.first.return_value = None
    session.execute.return_value = result
    with pytest.raises(HTTPException) as error:
        await reports.restrict_reporter(uuid4(), reports.ReportingRestriction(blocked=True, reason="Policy violation"), principal(), cast(AsyncSession, session))
    assert error.value.status_code == 404
    session.commit.assert_not_awaited()


def test_review_is_no_longer_a_decision() -> None:
    with pytest.raises(ValueError):
        reports.ReviewReportRequest.model_validate({"status": "reviewed"})


@pytest.mark.asyncio
async def test_resolved_report_cooldown(monkeypatch: pytest.MonkeyPatch) -> None:
    session = AsyncMock(spec=AsyncSession)
    session.scalar.side_effect = [False, True]
    session.execute.return_value = MagicMock()
    session.execute.return_value.first.return_value = None
    publish = AsyncMock()
    monkeypatch.setattr(reports, "publish_reports_changed", publish)
    request = reports.CreateReportRequest(target_type="user", target_user_id=uuid4(), reason_code="spam")
    with pytest.raises(HTTPException) as exc:
        await reports.create_report(request, reporter(), cast(AsyncSession, session))
    assert exc.value.status_code == 429
    session.commit.assert_not_awaited()
    publish.assert_not_awaited()
