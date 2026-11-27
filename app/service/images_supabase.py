import base64
import httpx
from io import BytesIO
from PIL import Image, ImageOps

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


def optimize_image(
    image: bytes,
    max_size: int = 1024,
    quality: int = 85,
) -> bytes:

    with Image.open(BytesIO(image)) as img:

        img = ImageOps.exif_transpose(img)

        img.thumbnail((max_size, max_size))

        img = img.convert("RGB")

        output = BytesIO()

        img.save(
            output,
            format="JPEG",
            quality=quality,
            optimize=True,
        )

        return output.getvalue()