from __future__ import annotations

import re
from enum import StrEnum


def is_custom_role(code: str) -> bool:
    return re.fullmatch(r"custom_[0-9a-f]{32}", code) is not None


class Role(StrEnum):
    VIEWER = "viewer"
    USER = "user"
    SUPERVISOR = "supervisor"
    ADMIN = "admin"
    SYSTEM_ADMINISTRATOR = "system_administrator"

    @classmethod
    def _missing_(cls, value: object) -> Role | None:
        # Stable opaque identifiers. Only the repository can authorize an existing role.
        if not isinstance(value, str) or not is_custom_role(value):
            return None
        member = str.__new__(cls, value)
        member._name_ = value
        member._value_ = value
        return member



ROLE_RANK = {
    Role.VIEWER: 10,
    Role.USER: 20,
    Role.SUPERVISOR: 40,
    Role.ADMIN: 80,
    Role.SYSTEM_ADMINISTRATOR: 100,
}


def can_manage_role(actor: Role, target: Role) -> bool:
    """Target hierarchy only. Callers must separately check the current action grant."""
    if actor == Role.SYSTEM_ADMINISTRATOR:
        return True
    if actor.value.startswith("custom_"):
        return target in (Role.USER, Role.VIEWER, Role.SUPERVISOR)
    return ROLE_RANK.get(target, 100) < ROLE_RANK[actor]
