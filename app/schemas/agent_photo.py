from uuid import UUID

from fastapi import UploadFile
from pydantic import BaseModel


class GenerateImageSchema(BaseModel):
    look_id: UUID
    photo: UploadFile | None = None