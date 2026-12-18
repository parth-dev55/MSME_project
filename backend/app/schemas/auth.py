import uuid
from pydantic import EmailStr, Field

from app.schemas import CamelModel


class RegisterRequest(CamelModel):
    full_name: str = Field(..., min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)


class LoginRequest(CamelModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class UserResponse(CamelModel):
    id: uuid.UUID
    email: str
    full_name: str
    is_demo: bool


class AuthResponse(CamelModel):
    access_token: str
    token_type: str = "Bearer"
    user: UserResponse
