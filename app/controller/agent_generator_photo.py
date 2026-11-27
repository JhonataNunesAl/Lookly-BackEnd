
from uuid import UUID
from typing import Annotated

from fastapi import APIRouter, Depends, Form
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db
from dependencies.auth import get_current_user_id
from schemas.agent_photo import GenerateImageSchema
from service.agent_generator_service import get_person_image, get_look_image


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
    person_image = await get_person_image(
        db=db,
        user_id=user_id,
        photo=data.photo,
    )

    look_image = await get_look_image(
        db=db,
        look_id=data.look_id,
    )

    return {
        "person_image": person_image,
        "look_image": look_image,
    }