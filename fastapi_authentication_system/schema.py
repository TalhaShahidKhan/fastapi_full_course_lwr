"""
Pydantic Validation Schemas
==========================

Defines request and response schemas for:
- Registration (`UserRegister`)
- Login (`UserLogin`)
- JWT Token response (`TokenResponse`)
- User Profile response (`UserProfileResponse`)
"""

import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
USERNAME_REGEX = re.compile(r"^[a-zA-Z0-9_]+$")


class UserRegister(BaseModel):
    """Validation schema for new user registration."""

    username: str = Field(
        min_length=3,
        max_length=50,
        description="3-50 characters: letters, numbers, underscores only",
    )
    email: str = Field(
        min_length=5,
        max_length=255,
        description="Valid email address",
    )
    full_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100,
        description="Optional display name",
    )
    password: str = Field(
        min_length=8,
        max_length=128,
        description="At least 8 characters, including 1 uppercase, 1 lowercase, and 1 digit",
    )

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        cleaned = value.strip()
        if not USERNAME_REGEX.match(cleaned):
            raise ValueError("Username may only contain letters, numbers, and underscores")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Invalid email address format")
        return cleaned

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, value: str) -> str:
        if not any(ch.isupper() for ch in value):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(ch.islower() for ch in value):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(ch.isdigit() for ch in value):
            raise ValueError("Password must contain at least one digit")
        return value


class UserLogin(BaseModel):
    """Validation schema for user login."""

    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Invalid email address format")
        return cleaned


class TokenResponse(BaseModel):
    """Response returned after successful login."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserProfileResponse(BaseModel):
    """Public user profile returned by registration and profile endpoints."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    is_active: bool
    created_at: datetime
