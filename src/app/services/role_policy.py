"""Rules for delegating access. Built-in role names and rank boundaries stay fixed."""
import re
import unicodedata

from src.entities.enums.role import Role

PROTECTED = {Role.SYSTEM_ADMINISTRATOR.value, Role.VIEWER.value}
DEPENDENCIES = {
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


def locked_codes(code: str, catalog: set[str]) -> set[str]:
    if code in PROTECTED:
        return catalog
    fixed = {"system.manage", "users.verify"}
    if code != "admin":
        fixed.update({"users.role.manage", "exhibitions.delete"})
    else:
        fixed.update({"reports.create", "works.upload", "exhibitions.participate"})
    # New signups always receive User. Do not let signup convey account administration.
    if code in {"user", "supervisor"}:
        fixed.update({"users.status.manage", "users.profile.edit"})
    if code == "user":
        # Only personal actions are configurable on the default signup role.
        personal = {"exhibitions.participate", "exhibitions.rate", "profile.read_own",
                    "reports.create", "works.delete_own", "works.edit_own", "works.like",
                    "works.save", "works.upload"}
        return {permission for permission in catalog if permission not in personal}
    return fixed & catalog


def validate_change(code: str, catalog: set[str], current: set[str], desired: set[str]) -> None:
    if code in PROTECTED or not desired <= catalog or (current ^ desired) & locked_codes(code, catalog):
        raise ValueError("This role or permission is protected.")
    if any(not required <= desired for key, required in DEPENDENCIES.items() if key in desired):
        raise ValueError("Required permissions are missing.")
