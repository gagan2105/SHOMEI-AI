"""SHOMEI AI - Organization Schemas"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class OrganizationBase(BaseModel):
    """Base organization schema."""
    name: str = Field(..., min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None
    tax_id: Optional[str] = Field(None, max_length=100)
    currency: str = Field(default="INR", pattern="^[A-Z]{3}$")
    timezone: str = Field(default="Asia/Kolkata")


class OrganizationCreate(OrganizationBase):
    """Organization creation request."""
    pass


class OrganizationUpdate(BaseModel):
    """Organization update request."""
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None
    tax_id: Optional[str] = Field(None, max_length=100)
    currency: Optional[str] = Field(None, pattern="^[A-Z]{3}$")
    timezone: Optional[str] = None
    is_active: Optional[bool] = None


class OrganizationResponse(OrganizationBase):
    """Organization response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    is_active: bool
    owner_id: UUID
    created_at: datetime
    updated_at: datetime


class OrganizationMemberResponse(BaseModel):
    """Organization member response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    user_id: UUID
    role: str
    joined_at: datetime
    invited_by: Optional[UUID] = None


class OrganizationInviteRequest(BaseModel):
    """Organization invitation request."""
    email: str
    role: str = Field(default="accountant")


class OrganizationSettings(BaseModel):
    """Organization settings."""
    auto_reconcile: bool = True
    require_approval_for_corrections: bool = True
    blockchain_enabled: bool = False
    ocr_language: str = "en"
    default_currency: str = "INR"
    notification_email: Optional[str] = None