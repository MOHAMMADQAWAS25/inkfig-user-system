from uuid import uuid4

import pytest
from fastapi import HTTPException, Response
from pydantic import ValidationError

from src.app.services.role_policy import role_name, validate_change
from src.entities.dto.administration import ChangeRoleRequest
from src.entities.enums.role import Role
from src.interface.api.routes.roles import RoleInput, owner
from src.interface.dependencies.authorization import Principal


def test_custom_role_roundtrip_and_no_grants_on_create() -> None:
    code = "custom_" + uuid4().hex
    assert ChangeRoleRequest.model_validate({"role": code}).role.value == code
    assert role_name("  Art    Jury  ") == "Art Jury"
    assert role_name("لجنة التحكيم") == "لجنة التحكيم"
    for value in ("viewer", "custom_admin", "garbage"):
        with pytest.raises(ValidationError):
            ChangeRoleRequest.model_validate({"role": value})
    with pytest.raises(ValidationError):
        RoleInput.model_validate({"name": "Jury", "permissions": ["system.manage"]})


@pytest.mark.parametrize("name", ["ADMIN", "System-Administrator", "مسؤول النظام", "1", "<b>test</b>", "a"*41])
def test_reserved_roles(name: str) -> None:
    with pytest.raises(ValueError):
        role_name(name)


@pytest.mark.parametrize("code", ["viewer", "user", "supervisor", "admin", "system_administrator", "custom_" + "a"*32])
def test_no_catalog_lock(code: str) -> None:
    assert Role(code).value == code
    grants = {"users.verify", "users.read", "exhibitions.organize", "exhibitions.delete", "reports.create"}
    validate_change(grants, grants)
    validate_change(grants, set())


def test_review_can_be_separate_from_organization() -> None:
    grants = {"exhibitions.manage", "exhibitions.remove_work"}
    validate_change(grants, grants)
    validate_change(grants, set())
    with pytest.raises(ValueError):
        validate_change(grants, {"exhibitions.remove_work"})
    with pytest.raises(ValueError):
        validate_change(grants, {"invented"})


@pytest.mark.asyncio
async def test_only_system_administrator_keeps_editor_even_after_revoking_all_grants() -> None:
    for role in (Role.ADMIN, Role.USER, Role.SUPERVISOR, Role.VIEWER, Role("custom_" + uuid4().hex)):
        with pytest.raises(HTTPException) as e:
            await owner(Principal(uuid4(), role, frozenset({"system.manage"})), Response())
        assert e.value.status_code == 403
    actor = Principal(uuid4(), Role.SYSTEM_ADMINISTRATOR, frozenset())
    response = Response()
    assert await owner(actor, response) == actor
    assert response.headers["Cache-Control"] == "private, no-store"
