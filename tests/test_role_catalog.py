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


@pytest.mark.parametrize("code,perm", [
    ("viewer", "works.like"), ("system_administrator", "works.like"),
    ("user", "reports.manage"), ("admin", "works.upload"), ("supervisor", "users.role.manage"),
    ("custom_" + "a"*32, "system.manage"), ("custom_" + "b"*32, "users.verify"),
])
def test_grant_and_revocation_protected(code: str, perm: str) -> None:
    with pytest.raises(ValueError):
        validate_change(code, {perm}, set(), {perm})
    with pytest.raises(ValueError):
        validate_change(code, {perm}, {perm}, set())


def test_review_can_be_separate_from_organization() -> None:
    grants = {"exhibitions.manage", "exhibitions.remove_work"}
    validate_change("supervisor", grants, set(), grants)
    validate_change("supervisor", grants, grants, set())
    with pytest.raises(ValueError):
        validate_change("supervisor", grants, grants, {"exhibitions.remove_work"})
    with pytest.raises(ValueError):
        validate_change("supervisor", grants, set(), {"invented"})


@pytest.mark.asyncio
async def test_owner_requires_both_role_and_grant() -> None:
    grant = frozenset({"system.manage"})
    for principal in (Principal(uuid4(), Role.ADMIN, grant),
                      Principal(uuid4(), Role.SYSTEM_ADMINISTRATOR, frozenset())):
        with pytest.raises(HTTPException) as e:
            await owner(principal, Response())
        assert e.value.status_code == 403
    actor = Principal(uuid4(), Role.SYSTEM_ADMINISTRATOR, grant)
    response = Response()
    assert await owner(actor, response) == actor
    assert response.headers["Cache-Control"] == "private, no-store"
