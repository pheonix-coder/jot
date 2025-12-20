from datetime import datetime
from pydantic import BaseModel

from app.schemas.user import UserOut


class PostBase(BaseModel):
    title: str
    content: str


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: str | None = None
    content: str | None = None


class PostOut(PostBase):
    id: int
    likes_count: int
    user_id: int
    user: UserOut
    created_at: datetime

    class Config:
        from_attributes = True
