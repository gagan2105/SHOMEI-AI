"""SHOMEI AI - Authentication Schemas"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.base import EmailAddress


class LoginRequest(BaseModel):
    """Login request."""
    email: EmailAddress
    password: str = Field(..., min_length=8, max_length=72)
    remember_me: bool = False


class RegisterRequest(BaseModel):
    """Registration request."""
    email: EmailAddress
    password: str = Field(..., min_length=8, max_length=72)
    full_name: str = Field(..., min_length=1, max_length=255)
    organization_name: Optional[str] = Field(None, min_length=1, max_length=255)


class PasswordChangeRequest(BaseModel):
    """Password change request."""
    current_password: str = Field(..., min_length=8, max_length=72)
    new_password: str = Field(..., min_length=8, max_length=72)


class PasswordResetRequest(BaseModel):
    """Password reset request."""
    email: EmailAddress


class PasswordResetConfirmRequest(BaseModel):
    """Password reset confirmation request."""
    token: str
    new_password: str = Field(..., min_length=8, max_length=72)


class TokenResponse(BaseModel):
    """Token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshTokenRequest(BaseModel):
    """Refresh token request."""
    refresh_token: str


class UserResponse(BaseModel):
    """User response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailAddress
    full_name: str
    is_active: bool
    is_verified: bool
    avatar_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None


class AuthResponse(BaseModel):
    """Authentication response with user and tokens."""
    user: UserResponse
    tokens: TokenResponse