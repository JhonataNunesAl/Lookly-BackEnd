import asyncio

from uuid import UUID
from fastapi import UploadFile, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from model.body_profile import BodyProfile
from model.look import Look
from .images_supabase import optimize_image

from service.images_supabase import (
    download_image,
    download_private_image,
    encode_image,
)


async def get_person_image(
    db: AsyncSession,
    user_id: UUID,
    photo: UploadFile | None = None,
) -> str:

    if photo is not None:
        image_content = await photo.read()

    else:
        result = await db.execute(
            select(BodyProfile).where(
                BodyProfile.profile_id == user_id
            )
        )

        body_profile = result.scalar_one_or_none()

        if body_profile is None or not body_profile.body_photo_key:
            raise HTTPException(
                status_code=422,
                detail="User body photo not found",
            )

        image_content = await download_private_image(
            bucket="body-photos",
            photo_key=body_profile.body_photo_key,
        )

    return encode_image(image_content)

async def get_look_image(
    db: AsyncSession,
    look_id: UUID,
) -> str:

    result = await db.execute(
        select(Look).where(Look.id == look_id)
    )

    look = result.scalar_one_or_none()

    if look is None:
        raise HTTPException(
            status_code=404,
            detail="Look not found",
        )

    if not look.photos:
        raise HTTPException(
            status_code=422,
            detail="Look has no photos",
        )

    image = await download_image(look.photos[0])

    optimized_image = await asyncio.to_thread(
        optimize_image,
        image,
    )

    return encode_image(optimized_image)