import asyncio
from io import BytesIO
from pathlib import PurePosixPath

from src.entities.exceptions.profile_avatar import AvatarStorageError
from src.infrastructure.config.settings import Settings
from src.infrastructure.integrations.r2_objects import Objects, PRIVATE, PUBLIC
from src.infrastructure.integrations.supabase_avatar_storage import SupabaseAvatarStorage


class R2AvatarStorage(SupabaseAvatarStorage):
    def __init__(self, settings: Settings):
        self.objects = Objects(settings)

    async def create_signed_upload(self, path: str) -> tuple[str, str]:
        try:
            return self.objects.sign("uploads/avatars/" + path, upload=True), "r2"
        except Exception as exc:
            raise AvatarStorageError from exc

    def public_url(self, path: str) -> str:
        return self.objects.url("avatars/" + path)

    async def object_is_valid(self, path: str, allowed_types: set[str], max_bytes: int) -> bool:
        def publish() -> bool:
            from PIL import Image
            from botocore.exceptions import ClientError  # type: ignore[import-untyped]
            key = "uploads/avatars/" + path
            if len(PurePosixPath(path).parts) != 2:
                return False
            try:
                data = self.objects.read(PRIVATE, key, max_bytes)
                with Image.open(BytesIO(data), formats=["JPEG", "WEBP", "PNG"]) as image:
                    mime = image.get_format_mimetype()
                    if not mime or mime not in allowed_types or image.width * image.height > 16_000_000:
                        return False
                    if path.rsplit(".", 1)[-1] != {"image/jpeg":"jpg", "image/png":"png", "image/webp":"webp"}[mime]:
                        return False
                    image.load()
            except (ValueError, OSError, Image.DecompressionBombError):
                return False
            except ClientError as error:
                if error.response["Error"]["Code"] == "NoSuchKey":
                    return False
                raise
            self.objects.put(PUBLIC, "avatars/" + path, data, mime)
            self.objects.delete(PRIVATE, key)
            return True
        try:
            return await asyncio.to_thread(publish)
        except Exception as exc:
            raise AvatarStorageError from exc

    async def delete(self, path: str) -> None:
        key = "avatars/" + path
        try:
            await asyncio.to_thread(self.objects.delete, PUBLIC, key)
            await self.objects.purge([key])
        except Exception as exc:
            raise AvatarStorageError from exc


def avatar_storage_for(settings: Settings) -> SupabaseAvatarStorage:
    if settings.media_storage_mode == "r2":
        return R2AvatarStorage(settings)
    return SupabaseAvatarStorage(settings.supabase_url, settings.supabase_secret_key, settings.profile_avatars_bucket)
