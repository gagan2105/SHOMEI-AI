"""SHOMEI AI - API Dependencies"""

from typing import Optional
from uuid import UUID

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.permissions import Permission, PermissionContext, Role
from app.core.security import verify_token
from app.models.organization import Organization, OrganizationMember
from app.models.user import User


def _extract_bearer_or_cookie_token(
    request: Request,
    authorization: Optional[str],
) -> Optional[str]:
    """Extract access token from Authorization header first, falling back to cookie."""
    if authorization:
        parts = authorization.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization header format",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return parts[1]
    return request.cookies.get(settings.ACCESS_TOKEN_COOKIE_NAME)


async def get_current_user_id(
    request: Request,
    authorization: Optional[str] = Header(None),
) -> str:
    """Extract and verify user ID from JWT access token (header or cookie)."""
    token = _extract_bearer_or_cookie_token(request, authorization)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = verify_token(token, "access")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_id


async def get_current_user_id_optional(
    request: Request,
    authorization: Optional[str] = Header(None),
) -> Optional[str]:
    """Extract user ID from JWT access token if present and valid."""
    try:
        token = _extract_bearer_or_cookie_token(request, authorization)
    except HTTPException:
        return None
    if not token:
        return None
    return verify_token(token, "access")


async def get_current_user(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Load the active authenticated User record from the database."""
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user identifier in token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    result = await db.execute(select(User).where(User.id == user_uuid))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


async def get_organization_id(
    x_organization_id: Optional[str] = Header(None),
) -> str:
    """Get organization ID from X-Organization-ID header."""
    if not x_organization_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing X-Organization-ID header",
        )
    try:
        UUID(x_organization_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid X-Organization-ID header format",
        )
    return x_organization_id


async def build_permission_context_for_org(
    db: AsyncSession,
    user: User,
    org_id: UUID,
) -> PermissionContext:
    """Resolve real RBAC permissions for a user within a specific organization."""
    org_result = await db.execute(
        select(Organization.id).where(Organization.id == org_id, Organization.is_active.is_(True))
    )
    if org_result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    membership_result = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == user.id,
        )
    )
    membership = membership_result.scalar_one_or_none()

    if membership is None:
        # Allow platform super_admin cross-org access only if explicitly assigned
        super_result = await db.execute(
            select(OrganizationMember.id).where(
                OrganizationMember.user_id == user.id,
                OrganizationMember.role == Role.SUPER_ADMIN.value,
            )
        )
        if super_result.first() is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not a member of this organization",
            )
        roles = [Role.SUPER_ADMIN]
    else:
        try:
            roles = [Role(membership.role)]
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Unrecognized organization role",
            )

    return PermissionContext(
        user_id=str(user.id),
        organization_id=str(org_id),
        roles=roles,
    )


async def get_permission_context(
    user: User = Depends(get_current_user),
    organization_id: str = Depends(get_organization_id),
    db: AsyncSession = Depends(get_db),
) -> PermissionContext:
    """Build database-backed permission context for the current user and org."""
    return await build_permission_context_for_org(db, user, UUID(organization_id))


def require_permission(permission: Permission):
    """Dependency factory for requiring a specific permission."""
    async def check_permission(
        context: PermissionContext = Depends(get_permission_context),
    ) -> PermissionContext:
        if not context.has_permission(permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission.value}",
            )
        return context
    return check_permission


def require_any_permission(permissions: list[Permission]):
    """Dependency factory for requiring any of the given permissions."""
    async def check_permission(
        context: PermissionContext = Depends(get_permission_context),
    ) -> PermissionContext:
        if not context.has_any_permission(permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: requires one of {[p.value for p in permissions]}",
            )
        return context
    return check_permission


def require_all_permissions(permissions: list[Permission]):
    """Dependency factory for requiring all of the given permissions."""
    async def check_permission(
        context: PermissionContext = Depends(get_permission_context),
    ) -> PermissionContext:
        if not context.has_all_permissions(permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: requires all of {[p.value for p in permissions]}",
            )
        return context
    return check_permission


class PaginationParams:
    """Common pagination parameters."""
    def __init__(
        self,
        page: int = 1,
        page_size: int = 20,
        sort_by: Optional[str] = None,
        sort_order: str = "desc",
    ):
        self.page = max(1, page)
        self.page_size = min(max(1, page_size), 100)
        self.sort_by = sort_by
        self.sort_order = sort_order.lower() if sort_order.lower() in ("asc", "desc") else "desc"

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


async def get_pagination_params(
    page: int = 1,
    page_size: int = 20,
    sort_by: Optional[str] = None,
    sort_order: str = "desc",
) -> PaginationParams:
    """Get pagination parameters from query."""
    return PaginationParams(page, page_size, sort_by, sort_order)


async def get_request_id(request: Request) -> str:
    """Get or generate request ID for correlation."""
    return request.headers.get(
        "X-Request-ID",
        request.state.request_id if hasattr(request.state, "request_id") else "",
    )
