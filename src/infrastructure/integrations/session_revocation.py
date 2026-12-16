import asyncio
import logging
from uuid import UUID

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.config.settings import get_settings
from src.infrastructure.db.postgres.models.user_profile import WebSocketConnectionModel

logger = logging.getLogger(__name__)


async def commit_session_revocation(session: AsyncSession, user_id: UUID) -> None:
    """Detach sockets in the same transaction as token revocation before calling AWS."""
    ids = list(await session.scalars(
        delete(WebSocketConnectionModel)
        .where(WebSocketConnectionModel.user_id == user_id)
        .returning(WebSocketConnectionModel.connection_id)
    ))
    await session.commit()
    if not ids:
        return
    # Delivery is best effort. Neither a stale socket nor an unavailable gateway
    # should undo the ban or make the caller retry a committed account change.
    try:
        endpoint = get_settings().websocket_management_endpoint
        if endpoint:
            async with asyncio.timeout(5):
                await _close_sockets(endpoint, ids)
    except Exception as error:
        logger.warning("Session disconnect incomplete (%s)", type(error).__name__)


async def _close_sockets(endpoint: str, ids: list[str]) -> None:
    import boto3  # type: ignore[import-untyped]
    from botocore.config import Config  # type: ignore[import-untyped]
    from botocore.exceptions import ClientError  # type: ignore[import-untyped]

    client = boto3.client("apigatewaymanagementapi", endpoint_url=endpoint,
                          config=Config(connect_timeout=1, read_timeout=1, retries={"max_attempts": 1}))
    slots = asyncio.Semaphore(8)

    def disconnect(connection: str) -> None:
        try:
            client.post_to_connection(ConnectionId=connection, Data=b'{"type":"session.revoked"}')
        except Exception as error:
            if isinstance(error, ClientError) and error.response["ResponseMetadata"]["HTTPStatusCode"] == 410:
                return
            logger.warning("Session signal failed (%s)", type(error).__name__)
        try:
            client.delete_connection(ConnectionId=connection)
        except ClientError as error:
            if error.response["ResponseMetadata"]["HTTPStatusCode"] != 410:
                logger.warning("Gateway disconnect failed (%s)", error.response["Error"]["Code"])
        except Exception as error:
            logger.warning("Gateway disconnect failed (%s)", type(error).__name__)

    async def close(connection: str) -> None:
        async with slots:
            await asyncio.to_thread(disconnect, connection)

    await asyncio.gather(*(close(connection) for connection in ids))
