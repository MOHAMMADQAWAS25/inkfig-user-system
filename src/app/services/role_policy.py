"""Rules for delegating access. Built-in role names and rank boundaries stay fixed."""
import re
import unicodedata

from src.entities.enums.role import Role

READ_ONLY_ROLES = frozenset({Role.VIEWER.value})

DEPENDENCIES = {
    "work_types.create": {"work_type_groups.manage"},
    "users.verify": {"users.read"},
    # A visible bundle of administrative tools. Never a hidden wildcard.
    "system.manage": {
        "users.profile.edit", "users.status.manage", "users.role.manage", "users.verify",
        "reports.manage", "suggestions.manage", "works.edit_any", "works.delete_any", "exhibitions.delete",
        "exhibition_works.edit_any", "exhibitions.remove_work", "work_type_groups.manage",
        "work_types.create", "work_types.edit", "work_types.delete",
    },
    "users.status.manage": {"users.read"},
    "users.profile.edit": {"users.read"},
    "users.role.manage": {"users.read"},
    "exhibitions.participate": {"works.upload"},
    "exhibitions.delete": {"exhibitions.organize"},
    "exhibitions.remove_work": {"exhibitions.manage"},
    "exhibition_works.edit_any": {"exhibitions.manage"},
}


def role_name(raw: str) -> str:
    name = " ".join(unicodedata.normalize("NFKC", raw).split())
    if not 2 <= len(name) <= 40 or not re.fullmatch(r"[\w][\w -]*", name) or not any(c.isalpha() for c in name):
        raise ValueError("Use 2 to 40 letters, numbers, spaces, underscores or hyphens.")
    compact = re.sub(r"[ _-]", "", name.casefold())
    if compact in {"viewer", "user", "admin", "administrator", "systemadmin", "systemadministrator",
                   "supervisor", "مسؤولالنظام", "مسؤول", "مشرف", "مستخدم", "زائر", "مشاهد"}:
        raise ValueError("This name is reserved for a built-in role.")
    return name


def validate_change(catalog: set[str], desired: set[str]) -> None:
    if not desired <= catalog:
        raise ValueError("Unknown permission.")
    if any(not required <= desired for key, required in DEPENDENCIES.items() if key in desired):
        raise ValueError("Required permissions are missing.")
