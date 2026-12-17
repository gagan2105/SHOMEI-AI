"""SHOMEI AI - User Schemas"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.base import EmailAddress


class UserBase(BaseModel):
    """Base user schema."""
    email: EmailAddress
    full_name: str = Field(..., min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    """User creation request."""
    password: str = Field(..., min_length=8, max_length=72)
    role: str = Field(default="accountant")


class UserUpdate(BaseModel):
    """User update request."""
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    avatar_url: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """User response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None


class UserWithOrganization(UserResponse):
    """User response with organization info."""
    organization_id: Optional[UUID] = None
    organization_name: Optional[str] = None
    role: Optional[str] = None


class UserProfileUpdate(BaseModel):
    """User profile update request."""
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    avatar_url: Optional[str] = None
    timezone: Optional[str] = None
    language: Optional[str] = Field(default="en")