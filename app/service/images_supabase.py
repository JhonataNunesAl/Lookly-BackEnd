import base64
import httpx

from core.supabase import get_supabase_client


async def download_image(url: str) -> bytes:
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(url)
        response.raise_for_status()

        return response.content


async def download_private_image(
    bucket: str,
    photo_key: str,
) -> bytes:

    supabase = await get_supabase_client()

    return await supabase.storage.from_(
        bucket
    ).download(photo_key)


def encode_image(image: bytes) -> str:
    return base64.b64encode(image).decode("utf-8")