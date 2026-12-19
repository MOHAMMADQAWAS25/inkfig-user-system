from collections.abc import Iterator
from unittest.mock import AsyncMock
from uuid import uuid4

from session_fixture import signed_access
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.app.services.administration_service import AdministrationService
from src.app.services.settings_service import SettingsService
from src.entities.dto.administration import UserAdministrationResponse
from src.entities.dto.settings import ProfileSettingsResponse
from src.entities.enums.role import Role
from src.entities.exceptions.settings import PhoneNumberAlreadyExistsError
from src.entities.repositories.administration import AdministrationRepository
from src.infrastructure.config.settings import Settings, get_settings
from src.interface.api.routes import administration, settings
from src.interface.dependencies.settings import get_settings_service

ACTOR, TARGET = uuid4(), uuid4()
PATH = f"/admin/users/{TARGET}/profile"
FORM = dict(college="medicine", full_name="Test Artist", phone_number="0500000000", gender="male", date_of_birth="2000-01-01")
CONFIG = Settings(jwt_secret="unit-test-admin-profile-edit-only-key")


def login(client: TestClient, role: Role, grant: bool = True) -> None:
    claims = {"sub": str(ACTOR), "role": role.value, "iss": CONFIG.jwt_issuer,
              "permissions": ["users.read", "users.profile.edit", "users.status.manage", "profile.read_own"] if grant else ["users.read"]}
    client.cookies.set("inkfig_access", signed_access(client.app, claims, CONFIG.jwt_secret))


@pytest.fixture
def editor() -> Iterator[tuple[TestClient, AsyncMock, AsyncMock]]:
    app = FastAPI()
    app.include_router(administration.router)
    app.include_router(settings.router)
    repo = AsyncMock(spec=AdministrationRepository)
    repo.profile_editor_role.return_value = Role.ADMIN
    repo.get_user.return_value = UserAdministrationResponse(
        user_id=TARGET, full_name="Test Artist", email="test@example.com", role=Role.USER, is_active=True)
    profiles = AsyncMock(spec=SettingsService)
    profile = ProfileSettingsResponse.model_validate(dict(**FORM, email="test@example.com",
                                                         backup_email="private@example.com", is_active=True))
    profiles.get_profile.return_value = profiles.update_profile.return_value = profile
    app.dependency_overrides[get_settings] = lambda: CONFIG
    app.dependency_overrides[administration.service] = lambda: AdministrationService(repo)
    app.dependency_overrides[get_settings_service] = lambda: profiles
    with TestClient(app) as client:
        yield client, repo, profiles


@pytest.mark.parametrize(("actor", "target", "allowed"), [
    (Role.USER, Role.USER, False), (Role.SUPERVISOR, Role.USER, True), (Role.SUPERVISOR, Role.ADMIN, False),
    (Role.ADMIN, Role.ADMIN, False), (Role.ADMIN, Role.SYSTEM_ADMINISTRATOR, False),
    (Role.ADMIN, Role.USER, True), (Role.ADMIN, Role.SUPERVISOR, True),
    (Role.SYSTEM_ADMINISTRATOR, Role.ADMIN, True),
])
def test_edit_scope(editor: tuple[TestClient, AsyncMock, AsyncMock], actor: Role, target: Role, allowed: bool) -> None:
    client, repo, profiles = editor
    repo.profile_editor_role.return_value = actor
    repo.get_user.return_value.role = target
    login(client, actor)
    for response in (client.get(PATH), client.put(PATH, json=FORM)):
        assert response.status_code == (200 if allowed else 403)
        if allowed:
            assert response.json() == FORM
            assert response.headers["cache-control"] == "private, no-store"
    if allowed:
        profiles.update_profile.assert_awaited_once()
        assert profiles.update_profile.await_args.args[0] == TARGET
    else:
        profiles.get_profile.assert_not_awaited()
        profiles.update_profile.assert_not_awaited()


def test_unauthorized_and_stale_sessions(editor: tuple[TestClient, AsyncMock, AsyncMock]) -> None:
    client, repo, profiles = editor
    assert client.get(PATH).status_code == 401
    login(client, Role.ADMIN, grant=False)
    assert client.put(PATH, json=FORM).status_code == 403
    login(client, Role.ADMIN)
    assert client.put(f"/admin/users/{ACTOR}/profile", json=FORM).status_code == 403
    repo.profile_editor_role.return_value = None
    assert client.get(PATH).status_code == 403
    repo.profile_editor_role.return_value = Role.SUPERVISOR
    assert client.put(PATH, json=FORM).status_code == 403
    profiles.update_profile.assert_not_awaited()


@pytest.mark.parametrize("role", [Role.USER, Role.ADMIN, Role.SYSTEM_ADMINISTRATOR])
def test_cannot_change_own_college(editor: tuple[TestClient, AsyncMock, AsyncMock], role: Role) -> None:
    client, _, profiles = editor
    login(client, role)
    assert client.put("/settings/profile", json=FORM).status_code == 422
    profiles.update_profile.assert_not_awaited()
    response = client.put("/settings/profile", json={k: v for k, v in FORM.items() if k != "college"})
    assert response.status_code == 200
    assert response.json()["college"] == "medicine"


def test_validates_only_profile_fields(editor: tuple[TestClient, AsyncMock, AsyncMock]) -> None:
    client, repo, profiles = editor
    login(client, Role.ADMIN)
    for field, value in (("full_name", "  "), ("phone_number", "123"), ("date_of_birth", "2999-01-01"),
                         ("college", "unlisted"), ("college", None), ("gender", "bad"), ("email", "new@example.com"), ("role", "admin"),
                         ("password", "changed"), ("backup_email", None), ("is_active", False)):
        assert client.put(PATH, json={**FORM, field: value}).status_code == 422
    profiles.update_profile.assert_not_awaited()
    profiles.update_profile.side_effect = PhoneNumberAlreadyExistsError
    assert client.put(PATH, json=FORM).status_code == 409
    repo.get_user.return_value = None
    assert client.get(PATH).status_code == 404


@pytest.mark.parametrize("scope", ["publishing", "participation"])
def test_restrictions(editor: tuple[TestClient, AsyncMock, AsyncMock], scope: str) -> None:
    client, repo, _ = editor
    url = f"/admin/users/{TARGET}/restrictions"
    from src.entities.dto.administration import UserRestrictions
    repo.restrictions.return_value = UserRestrictions(role=Role.USER, can_participate=True, is_active=True, publishing_blocked=False,
                                          participation_blocked=True, reporting_blocked=False)
    assert client.get(url).status_code == 401
    for role, target, allowed in [
        (Role.USER, Role.USER, False), (Role.SUPERVISOR, Role.USER, True), (Role.SUPERVISOR, Role.ADMIN, False),
        (Role.ADMIN, Role.ADMIN, False), (Role.ADMIN, Role.SYSTEM_ADMINISTRATOR, False),
        (Role.ADMIN, Role.SUPERVISOR, True), (Role.SYSTEM_ADMINISTRATOR, Role.ADMIN, True),
    ]:
        repo.status_manager_role.return_value = role
        repo.get_user.return_value.role = target
        login(client, role)
        response = client.get(url)
        assert response.status_code == (200 if allowed else 403)
        if allowed:
            assert response.headers["cache-control"] == "private, no-store"
        for blocked in (True, False):
            repo.set_restriction.reset_mock()
            result = client.put(url, json={"scope": scope, "blocked": blocked, "reason": "Policy violation"})
            assert result.status_code == (204 if allowed else 403)
            if allowed:
                assert repo.set_restriction.await_args.args[:2] == (TARGET, ACTOR)
                assert repo.set_restriction.await_args.args[2].blocked is blocked
                assert repo.set_restriction.await_args.args[2].scope == scope
            else:
                repo.set_restriction.assert_not_awaited()
    login(client, Role.ADMIN)
    repo.status_manager_role.return_value = Role.USER
    assert client.get(url).status_code == 403
    assert client.get(f"/admin/users/{ACTOR}/restrictions").status_code == 403
    assert client.put(url, json={"scope": "reporting", "blocked": True}).status_code == 422
    assert client.put(url, json={"scope": scope, "blocked": "false"}).status_code == 422
    login(client, Role.ADMIN, grant=False)
    assert client.get(url).status_code == 403
