"""SHOMEI AI - Base Schemas"""

import re
from datetime import datetime
from typing import Annotated, Any, Generic, Optional, TypeVar
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

_EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")


def validate_email_address(value: str) -> str:
    """Validate and normalize an email address without external runtime requirements."""
    normalized = value.strip().lower()
    if not normalized or len(normalized) > 254 or not _EMAIL_RE.match(normalized):
        raise ValueError("Invalid email address")
    return normalized


EmailAddress = Annotated[str, AfterValidator(validate_email_address)]


class TimestampMixin(BaseModel):
    """Mixin for created/updated timestamps."""
    created_at: datetime
    updated_at: datetime


class IDMixin(BaseModel):
    """Mixin for UUID ID."""
    id: UUID


# Generic Types
T = TypeVar("T")


class PaginationParams(BaseModel):
    """Pagination parameters."""
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    sort_by: Optional[str] = None
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper."""
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class SuccessResponse(BaseModel, Generic[T]):
    """Standard success response."""
    success: bool = True
    data: T
    message: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standard error response."""
    success: bool = False
    error: str
    code: str
    details: Optional[dict[str, Any]] = None


class MessageResponse(BaseModel):
    """Simple message response."""
    success: bool = True
    message: str


class BulkActionRequest(BaseModel):
    """Bulk action request."""
    ids: list[UUID]
    action: str


class BulkActionResponse(BaseModel):
    """Bulk action response."""
    success_count: int
    failed_count: int
    failed_ids: list[UUID]
    errors: list[str]