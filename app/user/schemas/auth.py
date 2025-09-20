from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from pydantic import EmailStr

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str  # usually user_id
    exp: datetime

class LoginRequest(BaseModel):
    id_token: str


class RefreshRequest(BaseModel):
    refresh_token: str

class OTPRequest(BaseModel):
    email: EmailStr

class OTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str
# ----------------------
# Login endpoint
# ----------------------    
