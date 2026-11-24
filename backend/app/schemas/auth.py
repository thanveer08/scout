"""
Pydantic schemas for authentication.
"""

from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    """Registration request."""
    email: str = Field(..., description="Valid email address")
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)


class UserLogin(BaseModel):
    """Login request."""
    email: str
    password: str


class UserResponse(BaseModel):
    """Public user information (never includes password hash)."""
    user_id: int
    email: str
    username: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """JWT token returned after successful login."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
