from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


# Base schema
class UserBase(BaseModel):
    first_name: str
    last_name: Optional[str] = None
    email: EmailStr


# For creating a user
class UserCreate(UserBase):
    otp: Optional[str] = None


# Response schema
class UserResponse(UserBase):
    id: int
    last_logged_in: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True
