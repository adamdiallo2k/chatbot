"""Authentication-related Pydantic models."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Request model for user registration."""

    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="User password (min 8 characters)")
    display_name: str = Field(..., min_length=1, max_length=255, description="User display name")


class LoginRequest(BaseModel):
    """Request model for user login."""

    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class UserResponse(BaseModel):
    """User data in responses."""

    id: int
    email: str
    display_name: str
    created_at: datetime


class AuthResponse(BaseModel):
    """Response model for authentication endpoints."""

    user: UserResponse
    token: str = Field(..., description="JWT access token")
