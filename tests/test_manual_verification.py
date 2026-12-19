from collections.abc import Iterator
from datetime import datetime, timezone
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.app.services.administration_service import AdministrationService
from src.entities.dto.administration import AccountStateConflict, UserAdministrationResponse, VerificationDetails
from src.entities.enums.role import Role
from src.entities.exceptions.registration import EmailDeliveryError
from src.entities.repositories.administration import AdministrationRepository, VerificationNotice
from src.infrastructure.config.settings import Settings, get_settings
from src.interface.api.routes import administration
from src.interface.dependencies.authorization import Principal, current_principal

ACTOR, TARGET = uuid4(), uuid4()
PATH = f"/admin/users/{TARGET}/verification"
FORM = dict(email="test@hebron.edu", ownership_confirmed=True, reason="  University reply  ")


@pytest.fixture
def verification(monkeypatch: pytest.MonkeyPatch) -> Iterator[tuple[TestClient, AsyncMock, AsyncMock]]:
    app = FastAPI()
    app.include_router(administration.router)
    repo = AsyncMock(spec=AdministrationRepository)
    repo.verifier_role.return_value = Role.SYSTEM_ADMINISTRATOR
    repo.status_manager_role.return_value = Role.SYSTEM_ADMINISTRATOR
    repo.get_user.return_value = UserAdministrationResponse(
        user_id=TARGET, full_name="Test", email=str(FORM["email"]), role=Role.USER,
        account_state="unverified", is_active=False)
    repo.verification_details.return_value = VerificationDetails(method="pending", verified_at=None)
    repo.verify_pending.return_value = VerificationDetails(
        method="manual", verified_at=datetime.now(timezone.utc), verified_by=ACTOR, reason="University reply")
    notice = AsyncMock(spec=VerificationNotice)
    monkeypatch.setattr(administration, "verification_email", lambda _: notice)
    app.dependency_overrides[get_settings] = lambda: Settings()
    app.dependency_overrides[administration.service] = lambda: AdministrationService(repo)
    app.dependency_overrides[current_principal] = lambda: Principal(
        ACTOR, Role.SYSTEM_ADMINISTRATOR, frozenset({"users.verify", "users.status.manage"}))
    with TestClient(app) as client:
        yield client, repo, notice


Fixture = tuple[TestClient, AsyncMock, AsyncMock]


@pytest.mark.parametrize("failed", [True, False])
def test_proof_audit_and_notice(verification: Fixture, failed: bool) -> None:
    client, repo, notice = verification
    if failed:
        notice.send_manual_verification.side_effect = EmailDeliveryError()
    assert client.get(PATH).json()["can_verify"]
    result = client.post(PATH, json=FORM)
    assert result.status_code == 200 and result.headers["cache-control"] == "private, no-store"
    assert result.json()["notification_sent"] is not failed
    assert result.json()["verified_by"] == str(ACTOR)
    repo.verify_pending.assert_awaited_once_with(TARGET, ACTOR, FORM["email"], "University reply")
    notice.send_manual_verification.assert_awaited_once_with(FORM["email"])


@pytest.mark.parametrize("change", [{"reason":"   "}, {"reason":"a"*256}, {"ownership_confirmed":False},
                                    {"ownership_confirmed":"yes"}, {"verified_by":str(ACTOR)}])
def test_invalid_proof(verification: Fixture, change: dict[str, object]) -> None:
    client, repo, _ = verification
    assert client.post(PATH, json={**FORM, **change}).status_code == 422
    repo.verify_pending.assert_not_awaited()


def test_admin_verification_follows_current_grant_and_hierarchy(verification: Fixture) -> None:
    client, repo, notice = verification
    assert isinstance(client.app, FastAPI)
    client.app.dependency_overrides[current_principal] = lambda: Principal(
        ACTOR, Role.ADMIN, frozenset({"users.status.manage", "users.verify"}))
    repo.status_manager_role.return_value = Role.ADMIN
    assert client.get(PATH).json()["can_verify"] is False
    assert client.post(PATH, json=FORM).status_code == 403
    repo.verifier_role.return_value = Role.ADMIN
    assert client.get(PATH).json()["can_verify"] is True
    repo.get_user.return_value.role = Role.ADMIN
    assert client.get(PATH).status_code == 403
    repo.verify_pending.assert_not_awaited()
    notice.send_manual_verification.assert_not_awaited()


def test_revoked_grant_self_and_repeat(verification: Fixture) -> None:
    client, repo, notice = verification
    assert client.post(f"/admin/users/{ACTOR}/verification", json=FORM).status_code == 403
    repo.verifier_role.return_value = None
    assert client.post(PATH, json=FORM).status_code == 403
    repo.verifier_role.return_value = Role.SYSTEM_ADMINISTRATOR
    assert client.post(PATH, json={**FORM, "email":"other@hebron.edu"}).status_code == 409
    repo.verify_pending.side_effect = AccountStateConflict()
    assert client.post(PATH, json=FORM).status_code == 409
    repo.get_user.return_value.is_active = True
    assert client.post(PATH, json=FORM).status_code == 409
    assert repo.verify_pending.await_count == 1
    notice.send_manual_verification.assert_not_awaited()
