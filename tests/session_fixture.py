"""Give endpoint tests a current database identity separate from their signed cookie."""
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, Mock

import jwt
from fastapi import FastAPI

from src.interface.dependencies.authorization import access_session


def signed_access(app: Any, claims: dict[str, Any], secret: str) -> str:
    assert isinstance(app, FastAPI)
    db = AsyncMock()
    result = Mock()
    result.first.return_value = SimpleNamespace(role_code=claims["role"], permissions=claims["permissions"])
    db.execute.return_value = result
    app.dependency_overrides[access_session] = lambda: db
    return jwt.encode({**claims, "type": "access", "exp": 4102444800, "ver": 1}, secret, algorithm="HS256")
