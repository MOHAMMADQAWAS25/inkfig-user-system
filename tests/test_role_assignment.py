from unittest.mock import AsyncMock
from uuid import uuid4

from session_fixture import signed_access
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.app.services.administration_service import AdministrationDeniedError, AdministrationService
from src.entities.dto.administration import UserAdministrationResponse
from src.entities.enums.role import Role
from src.entities.repositories.administration import AdministrationRepository
from src.infrastructure.config.settings import Settings, get_settings
from src.interface.api.routes import administration


@pytest.mark.parametrize("actor", [Role.ADMIN, Role.SYSTEM_ADMINISTRATOR])
def test_viewer_is_readable_but_cannot_be_assigned(actor: Role) -> None:
    actor_id, target_id = uuid4(), uuid4()
    settings = Settings(jwt_secret=uuid4().hex)
    repo = AsyncMock(spec=AdministrationRepository)
    target = UserAdministrationResponse(
        user_id=target_id, full_name="Artist", email="test@example.com", role=Role.USER, is_active=True)
    repo.get_user.return_value = target
    app = FastAPI()
    app.include_router(administration.router)
    app.dependency_overrides[administration.service] = lambda: AdministrationService(repo)
    app.dependency_overrides[get_settings] = lambda: settings
    path = f"/admin/users/{target_id}/role"

    with TestClient(app) as client:
        claims = {"sub": str(actor_id), "role": actor.value, "iss": settings.jwt_issuer,
                  "permissions": ["system.manage" if actor == Role.SYSTEM_ADMINISTRATOR else "users.role.manage"]}
        client.cookies.set("inkfig_access", signed_access(app, claims, settings.jwt_secret))
        denied = client.patch(path, json={"role": "viewer"})
        assert denied.status_code == 422
        assert denied.json()["detail"][0]["loc"] == ["body", "role"]
        repo.get_user.assert_not_awaited()
        repo.set_role.assert_not_awaited()

        repo.get_user.side_effect = [target.model_copy(update={"role": Role.VIEWER}), target]
        allowed = client.patch(path, json={"role": "user"})
        assert allowed.status_code == 200
        assert allowed.json()["role"] == "user"
        repo.set_role.assert_awaited_once_with(target_id, Role.USER, actor_id)


@pytest.mark.parametrize("actor", [Role.ADMIN, Role.SYSTEM_ADMINISTRATOR])
def test_service_denies_viewer_even_without_request_validation(actor: Role) -> None:
    target = UserAdministrationResponse(
        user_id=uuid4(), full_name="Artist", email="test@example.com", role=Role.USER, is_active=True)
    with pytest.raises(AdministrationDeniedError):
        AdministrationService._assert_can_manage(uuid4(), actor, target, Role.VIEWER)
