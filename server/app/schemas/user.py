from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(min_length=2, max_length=15)
    full_name: str = Field(min_length=3, max_length=50)


class UserCreate(UserBase):
    password: str = Field(min_length=8)


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    username: str | None = Field(default=None, min_length=2, max_length=15)
    full_name: str | None = Field(default=None, min_length=3, max_length=50)


class UserOut(BaseModel):
    id: int
    email: EmailStr
    username: str
    full_name: str
    created_at: datetime

    class Config:
        from_attributes = True
