import httpx
import base64


async def download_image(
    url: str,
) -> bytes:
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()

        return response.content



def encode_image(image: bytes) -> str:
    return base64.b64encode(image).decode("utf-8")


