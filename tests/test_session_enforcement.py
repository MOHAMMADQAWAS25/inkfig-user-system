from types import SimpleNamespace
from datetime import datetime, timezone
from unittest.mock import AsyncMock, Mock, patch
from uuid import uuid4

import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from src import websocket_handler
from src.entities.exceptions.authentication import InvalidRefreshTokenError
from src.infrastructure.config.settings import Settings, get_settings
from src.infrastructure.db.postgres.session import get_database_session
from src.infrastructure.integrations.session_revocation import commit_session_revocation
from src.infrastructure.repositories.authentication_repository import SqlAlchemyAuthenticationRepository
from src.interface.dependencies.authorization import require_permission

settings = Settings(jwt_secret="test-only-key-for-session-regression-tests")


def test_live_permissions_and_ban_are_checked_once_per_request() -> None:
    app = FastAPI()
    db = AsyncMock(spec=AsyncSession)
    row = Mock()
    db.execute.return_value = row
    app.dependency_overrides[get_database_session] = lambda: db
    app.dependency_overrides[get_settings] = lambda: settings

    @app.get("/", dependencies=[Depends(require_permission("users.read")), Depends(require_permission("users.status.manage"))])
    async def protected() -> bool:
        return True

    user = uuid4()
    claims = {"sub": str(user), "ver": 4, "iss": settings.jwt_issuer, "exp": 4102444800,
              "type": "access", "permissions": ["system.manage"], "role": "system_administrator"}
    with TestClient(app) as client:
        for invalid in ({"type": "websocket"}, {"ver": True}, {"ver": None}, {"exp": 1}):
            client.cookies.set("inkfig_access", jwt.encode({**claims, **invalid}, settings.jwt_secret, algorithm="HS256"))
            assert client.get("/").status_code == 401
        db.execute.assert_not_awaited()
        client.cookies.set("inkfig_access", jwt.encode(claims, settings.jwt_secret, algorithm="HS256"))
        row.first.return_value = SimpleNamespace(role_code="admin", permissions=["users.read", "users.status.manage"])
        assert client.get("/").status_code == 200
        db.execute.assert_awaited_once()
        sql, params = db.execute.await_args.args
        assert params == {"uid": user, "version": 4}
        assert all(field in str(sql) for field in ("a.token_version", "a.is_active", "a.account_status = 'active'", "role_permissions"))
        row.first.return_value.permissions = ["users.read"]
        assert client.get("/").status_code == 403
        row.first.return_value = None
        assert client.get("/").status_code == 401


@pytest.mark.asyncio
async def test_revocation_prevents_in_flight_refresh_from_creating_new_session() -> None:
    db = AsyncMock(spec=AsyncSession)
    db.scalar.return_value = None
    with pytest.raises(InvalidRefreshTokenError):
        await SqlAlchemyAuthenticationRepository(db).store_refresh_token(
            uuid4(), uuid4(), "hash", datetime.now(timezone.utc), expected_version=4)
    query = str(db.scalar.await_args.args[0])
    assert "FOR UPDATE" in query and "token_version =" in query
    db.add.assert_not_called()
    db.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_connect_rechecks_ticket_after_ban_or_role_change() -> None:
    db = AsyncMock(spec=AsyncSession)
    event = {"requestContext": {"routeKey": "$connect", "connectionId": "demo"}}
    claims = {"sub": str(uuid4()), "type": "websocket", "iss": settings.jwt_issuer, "exp": 4102444800}
    with patch.object(websocket_handler, "get_session_factory") as factory, patch.object(websocket_handler, "get_settings", return_value=settings):
        factory.return_value.return_value.__aenter__.return_value = db
        for version, valid, expected in [({}, True, 401), ({"ver": 2}, False, 401), ({"ver": 3}, True, 200)]:
            ticket = jwt.encode({**claims, **version}, settings.jwt_secret, algorithm="HS256")
            db.scalar.return_value = valid
            result = await websocket_handler._handle({**event, "queryStringParameters": {"ticket": ticket}})
            assert result["statusCode"] == expected
        db.merge.assert_awaited_once()
        assert "FOR SHARE OF a" in str(db.scalar.await_args.args[0])


@pytest.mark.asyncio
async def test_disconnect_signals_all_tabs_after_commit_and_handles_failed_signal() -> None:
    db = AsyncMock(spec=AsyncSession)
    db.scalars.return_value = ["one", "two"]
    gateway = Mock()
    gateway.post_to_connection.side_effect = [None, RuntimeError()]
    gateway.delete_connection.side_effect = lambda **kwargs: db.commit.assert_awaited_once()
    with patch("src.infrastructure.integrations.session_revocation.get_settings",
               return_value=SimpleNamespace(websocket_management_endpoint="https://example.test")), \
            patch("boto3.client", return_value=gateway):
        await commit_session_revocation(db, uuid4())
    db.commit.assert_awaited_once()
    assert "DELETE FROM websocket_connections" in str(db.scalars.await_args.args[0])
    assert {c.kwargs["ConnectionId"] for c in gateway.delete_connection.call_args_list} == {"one", "two"}
    assert gateway.post_to_connection.call_count == 2
    assert gateway.post_to_connection.call_args.kwargs["Data"] == b'{"type":"session.revoked"}'
