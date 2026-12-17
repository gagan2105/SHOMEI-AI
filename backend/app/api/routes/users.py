"""SHOMEI AI - User Routes"""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user, require_permission
from app.core.database import get_db
from app.core.permissions import Permission, PermissionContext
from app.models.organization import Organization, OrganizationMember
from app.models.user import User
from app.schemas.user import UserProfileUpdate, UserResponse, UserWithOrganization

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_my_profile(user: User = Depends(get_current_user)) -> UserResponse:
    """Return the authenticated user's profile."""
    return UserResponse.model_validate(user)


@router.patch("/me", response_model=UserResponse)
async def update_my_profile(
    payload: UserProfileUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """Update the authenticated user's own profile fields."""
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(user, field, value)
    await db.flush()
    return UserResponse.model_validate(user)


@router.get("/", response_model=List[UserWithOrganization])
async def list_organization_users(
    context: PermissionContext = Depends(require_permission(Permission.USER_READ)),
    db: AsyncSession = Depends(get_db),
) -> List[UserWithOrganization]:
    """List users belonging to the active organization (tenant isolated)."""
    org_id = UUID(context.organization_id)
    result = await db.execute(
        select(User, OrganizationMember.role, Organization.name)
        .join(OrganizationMember, OrganizationMember.user_id == User.id)
        .join(Organization, Organization.id == OrganizationMember.organization_id)
        .where(OrganizationMember.organization_id == org_id)
        .order_by(User.full_name.asc())
    )
    rows = result.all()
    items: List[UserWithOrganization] = []
    for u, role, org_name in rows:
        base = UserResponse.model_validate(u).model_dump()
        items.append(
            UserWithOrganization(
                **base,
                organization_id=org_id,
                organization_name=org_name,
                role=role,
            )
        )
    return items


@router.get("/{user_id}", response_model=UserWithOrganization)
async def get_organization_user(
    user_id: UUID,
    context: PermissionContext = Depends(require_permission(Permission.USER_READ)),
    db: AsyncSession = Depends(get_db),
) -> UserWithOrganization:
    """Get a user within the active organization (returns 404 across tenants)."""
    org_id = UUID(context.organization_id)
    result = await db.execute(
        select(User, OrganizationMember.role, Organization.name)
        .join(OrganizationMember, OrganizationMember.user_id == User.id)
        .join(Organization, Organization.id == OrganizationMember.organization_id)
        .where(
            OrganizationMember.organization_id == org_id,
            User.id == user_id,
        )
    )
    row = result.first()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in this organization",
        )
    u, role, org_name = row
    base = UserResponse.model_validate(u).model_dump()
    return UserWithOrganization(
        **base,
        organization_id=org_id,
        organization_name=org_name,
        role=role,
    )
