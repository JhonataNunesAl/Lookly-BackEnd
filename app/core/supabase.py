from supabase import AsyncClient, acreate_client

from core.config import settings


async def get_supabase_client() -> AsyncClient:
    return await acreate_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_SERVICE_KEY,
    )