from io import BytesIO
from unittest.mock import AsyncMock, Mock

import pytest
from PIL import Image

from src.infrastructure.config.settings import Settings
from src.infrastructure.integrations.avatar_storage import R2AvatarStorage, avatar_storage_for
from src.infrastructure.integrations.r2_objects import PRIVATE, PUBLIC
from src.infrastructure.integrations.supabase_avatar_storage import SupabaseAvatarStorage


def test_existing_credentials_do_not_activate_r2() -> None:
    assert type(avatar_storage_for(Settings(r2_account_id="account", media_storage_mode="legacy"))) is SupabaseAvatarStorage


@pytest.mark.asyncio
async def test_avatar_stages_privately_then_only_valid_bytes_are_published() -> None:
    storage = avatar_storage_for(Settings(media_storage_mode="r2", r2_media_base_url="https://media.invalid",
                                         r2_account_id="example", r2_access_key_id="test", r2_secret_access_key="test"))
    assert isinstance(storage, R2AvatarStorage)
    url, token = await storage.create_signed_upload("user/avatar.png")
    assert token == "r2" and "/inkfig-video-staging/uploads/avatars/user/avatar.png" in url
    assert storage.public_url("user/avatar.png") == "https://media.invalid/avatars/user/avatar.png"
    objects = Mock()
    storage.objects = objects
    objects.read.return_value = b"invalid"
    assert not await storage.object_is_valid("user/avatar.png", {"image/png"}, 2048)
    objects.put.assert_not_called()
    output = BytesIO()
    Image.new("RGB", (12, 12)).save(output, "PNG")
    objects.read.return_value = output.getvalue()
    assert await storage.object_is_valid("user/avatar.png", {"image/png"}, 2048)
    objects.read.assert_called_with(PRIVATE, "uploads/avatars/user/avatar.png", 2048)
    objects.put.assert_called_once_with(PUBLIC, "avatars/user/avatar.png", output.getvalue(), "image/png")
    objects.purge = AsyncMock()
    await storage.delete("user/avatar.png")
    objects.delete.assert_called_with(PUBLIC, "avatars/user/avatar.png")
    objects.purge.assert_awaited_once_with(["avatars/user/avatar.png"])
