from uuid import UUID
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db
from dependencies.auth import get_current_user_id
from schemas.agent_photo import GenerateImageSchema
from model.body_profile import BodyProfile
from service.images_supabase import download_private_image, encode_image


router = APIRouter(
    prefix="/ai",
    tags=["AI"],
)


@router.post("/generate-image/")
async def generate_image(
    data: Annotated[GenerateImageSchema, Form()],
    db: Annotated[AsyncSession, Depends(get_db)],
    user_id: UUID = Depends(get_current_user_id),
):
    if data.photo is None:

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

    else:
        image_content = await data.photo.read()

    image_base64 = encode_image(image_content)

    return {"image_body": image_base64}