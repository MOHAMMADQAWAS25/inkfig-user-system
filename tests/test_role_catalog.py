from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi import HTTPException, Response
from pydantic import ValidationError

from src.app.services.role_policy import READ_ONLY_ROLES, role_name, validate_change
from src.entities.dto.administration import ChangeRoleRequest
from src.entities.enums.role import Role
from src.interface.api.routes.roles import Grants, RoleInput, delete_role, owner, update_grants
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


@pytest.mark.asyncio
@pytest.mark.parametrize("desired", [set(), {"works.like"}, {"users.read"}])
async def test_viewer_rejects_every_update_even_for_owner(desired: set[str]) -> None:
    db = AsyncMock()
    actor = Principal(uuid4(), Role.SYSTEM_ADMINISTRATOR, frozenset())
    data = Grants(permissions=desired, expected=set(), affected=0)
    with pytest.raises(HTTPException) as denied:
        await update_grants("viewer", data, db, actor)
    assert denied.value.status_code == 403
    assert not db.mock_calls


@pytest.mark.parametrize("code", ["user", "supervisor", "admin", "system_administrator", "custom_" + "a"*32])
def test_other_roles_remain_editable(code: str) -> None:
    assert code not in READ_ONLY_ROLES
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


@pytest.mark.asyncio
@pytest.mark.parametrize("code", [r.value for r in Role] + ["custom_", "custom_admin", "future_system_role"])
async def test_delete_denies_system_and_unknown_role_codes_before_writes(code: str) -> None:
    db = AsyncMock()
    actor = Principal(uuid4(), Role.SYSTEM_ADMINISTRATOR, frozenset())
    with pytest.raises(HTTPException) as denied:
        await delete_role(code, db, actor, 0)
    assert denied.value.status_code == 403
    assert not db.mock_calls


@pytest.mark.asyncio
async def test_delete_rechecks_owner_and_rejects_stale_membership() -> None:
    db = AsyncMock()
    code = "custom_" + uuid4().hex
    actor = Principal(uuid4(), Role.SYSTEM_ADMINISTRATOR, frozenset())
    db.scalar.return_value = None
    with pytest.raises(HTTPException) as denied:
        await delete_role(code, db, actor, 1)
    assert denied.value.status_code == 403
    db.scalar.side_effect = [1, "Team", 2]
    db.scalars.return_value = []
    with pytest.raises(HTTPException) as stale:
        await delete_role(code, db, actor, 1)
    assert stale.value.status_code == 409
    db.rollback.assert_awaited_once()
    db.commit.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize("count", [0, 2])
async def test_custom_deletion_commits_before_notifying(count: int) -> None:
    from unittest.mock import patch

    db = AsyncMock()
    code = "custom_" + uuid4().hex
    actor = Principal(uuid4(), Role.SYSTEM_ADMINISTRATOR, frozenset())
    db.scalar.side_effect = [1, "Team", count]
    db.scalars.return_value = ["active"] if count else []
    with patch("src.interface.api.routes.roles._publish", new_callable=AsyncMock) as publish:
        async def check_commit(*args: object) -> None:
            db.commit.assert_awaited_once()
        publish.side_effect = check_commit
        assert await delete_role(code, db, actor, count) == {"affected": count}
        if count:
            publish.assert_awaited_once_with(db, ["active"], "access.changed")
        else:
            publish.assert_not_called()
    db.commit.assert_awaited_once()
