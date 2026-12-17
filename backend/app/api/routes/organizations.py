"""SHOMEI AI - Organization Routes"""

import re
from typing import List
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import build_permission_context_for_org, get_current_user
from app.core.database import get_db
from app.core.permissions import Permission, PermissionContext, Role
from app.models.organization import Organization, OrganizationMember
from app.models.user import User
from app.schemas.audit import AuditEventType
from app.schemas.base import MessageResponse
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationInviteRequest,
    OrganizationMemberResponse,
    OrganizationResponse,
    OrganizationUpdate,
)
from app.services.audit import record_audit_event

router = APIRouter()


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return slug or f"org-{uuid4().hex[:8]}"


def _parse_role(role_str: str) -> Role:
    try:
        return Role(role_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role '{role_str}'. Allowed: {[r.value for r in Role]}",
        )


def _assert_role_assignment_allowed(context: PermissionContext, target_role: Role) -> None:
    if target_role == Role.SUPER_ADMIN and Role.SUPER_ADMIN not in context.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only super_admin can assign the super_admin role",
        )


async def _require_org_permission(
    db: AsyncSession,
    user: User,
    org_id: UUID,
    permission: Permission,
) -> PermissionContext:
    # Always resolve permissions against the path org_id to prevent header/path mismatch attacks
    context = await build_permission_context_for_org(db, user, org_id)
    if not context.has_permission(permission):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Permission denied: {permission.value}",
        )
    return context


@router.post("/", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    payload: OrganizationCreate,
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrganizationResponse:
    """Create a new organization and assign the creator as org_admin."""
    base_slug = _slugify(payload.name)
    slug = base_slug
    exists = await db.execute(select(Organization.id).where(Organization.slug == slug))
    if exists.scalar_one_or_none() is not None:
        slug = f"{base_slug}-{uuid4().hex[:6]}"

    org = Organization(
        name=payload.name.strip(),
        slug=slug,
        display_name=payload.display_name or payload.name.strip(),
        description=payload.description,
        website=payload.website,
        address=payload.address,
        tax_id=payload.tax_id,
        currency=payload.currency,
        timezone=payload.timezone,
        owner_id=user.id,
    )
    db.add(org)
    await db.flush()

    db.add(
        OrganizationMember(
            organization_id=org.id,
            user_id=user.id,
            role=Role.ORG_ADMIN.value,
            invited_by=user.id,
        )
    )
    await record_audit_event(
        db,
        organization_id=org.id,
        user_id=user.id,
        event_type=AuditEventType.ORGANIZATION_CREATED,
        resource_type="organization",
        resource_id=org.id,
        action="create",
        description=f"Organization '{org.name}' created",
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return OrganizationResponse.model_validate(org)


@router.get("/", response_model=List[OrganizationResponse])
async def list_my_organizations(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[OrganizationResponse]:
    """List active organizations the authenticated user belongs to."""
    result = await db.execute(
        select(Organization)
        .join(OrganizationMember, OrganizationMember.organization_id == Organization.id)
        .where(OrganizationMember.user_id == user.id, Organization.is_active.is_(True))
        .order_by(Organization.created_at.desc())
    )
    orgs = result.scalars().all()
    return [OrganizationResponse.model_validate(org) for org in orgs]


@router.get("/{org_id}", response_model=OrganizationResponse)
async def get_organization(
    org_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrganizationResponse:
    """Get details for an organization the user has access to."""
    await _require_org_permission(db, user, org_id, Permission.ORG_READ)
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalar_one()
    return OrganizationResponse.model_validate(org)


@router.patch("/{org_id}", response_model=OrganizationResponse)
async def update_organization(
    org_id: UUID,
    payload: OrganizationUpdate,
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrganizationResponse:
    """Update organization metadata (requires org:update permission)."""
    await _require_org_permission(db, user, org_id, Permission.ORG_UPDATE)
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalar_one()

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(org, field, value)
    await db.flush()

    await record_audit_event(
        db,
        organization_id=org.id,
        user_id=user.id,
        event_type=AuditEventType.ORGANIZATION_UPDATED,
        resource_type="organization",
        resource_id=org.id,
        action="update",
        description=f"Organization '{org.name}' updated",
        metadata={"updated_fields": sorted(updates.keys())},
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return OrganizationResponse.model_validate(org)


@router.get("/{org_id}/members", response_model=List[OrganizationMemberResponse])
async def list_organization_members(
    org_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[OrganizationMemberResponse]:
    """List members of an organization (requires org:read)."""
    await _require_org_permission(db, user, org_id, Permission.ORG_READ)
    result = await db.execute(
        select(OrganizationMember)
        .where(OrganizationMember.organization_id == org_id)
        .order_by(OrganizationMember.joined_at.asc())
    )
    members = result.scalars().all()
    return [OrganizationMemberResponse.model_validate(m) for m in members]


@router.post(
    "/{org_id}/members",
    response_model=OrganizationMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_organization_member(
    org_id: UUID,
    payload: OrganizationInviteRequest,
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrganizationMemberResponse:
    """Add an existing user to an organization with a specified role."""
    context = await _require_org_permission(db, user, org_id, Permission.ORG_MANAGE_MEMBERS)
    role = _parse_role(payload.role)
    _assert_role_assignment_allowed(context, role)

    target_email = payload.email.strip().lower()
    target_user_result = await db.execute(select(User).where(User.email == target_email))
    target_user = target_user_result.scalar_one_or_none()
    if target_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No user found with that email address",
        )

    existing = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == target_user.id,
        )
    )
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already a member of this organization",
        )

    member = OrganizationMember(
        organization_id=org_id,
        user_id=target_user.id,
        role=role.value,
        invited_by=user.id,
    )
    db.add(member)
    await db.flush()

    await record_audit_event(
        db,
        organization_id=org_id,
        user_id=user.id,
        event_type=AuditEventType.USER_CREATED,
        resource_type="organization_member",
        resource_id=member.id,
        action="add_member",
        description=f"Added {target_user.email} to organization as {role.value}",
        metadata={"member_user_id": str(target_user.id), "role": role.value},
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return OrganizationMemberResponse.model_validate(member)


class MemberRoleUpdate(BaseModel):
    """Request body for updating a member's organization role."""
    role: str = Field(..., min_length=1, max_length=50)


@router.patch("/{org_id}/members/{member_user_id}", response_model=OrganizationMemberResponse)
async def update_member_role(
    org_id: UUID,
    member_user_id: UUID,
    payload: MemberRoleUpdate,
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrganizationMemberResponse:
    """Update an organization member's role (requires user:manage_roles)."""
    context = await _require_org_permission(db, user, org_id, Permission.USER_MANAGE_ROLES)
    new_role = _parse_role(payload.role)
    _assert_role_assignment_allowed(context, new_role)

    result = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == member_user_id,
        )
    )
    member = result.scalar_one_or_none()
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization member not found",
        )

    old_role = member.role
    if old_role == Role.SUPER_ADMIN.value and Role.SUPER_ADMIN not in context.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only super_admin can modify a super_admin membership",
        )

    member.role = new_role.value
    await db.flush()

    await record_audit_event(
        db,
        organization_id=org_id,
        user_id=user.id,
        event_type=AuditEventType.ROLE_CHANGED,
        resource_type="organization_member",
        resource_id=member.id,
        action="role_change",
        description=f"Changed member role from {old_role} to {new_role.value}",
        metadata={"member_user_id": str(member_user_id), "old_role": old_role, "new_role": new_role.value},
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return OrganizationMemberResponse.model_validate(member)


@router.delete("/{org_id}/members/{member_user_id}", response_model=MessageResponse)
async def remove_organization_member(
    org_id: UUID,
    member_user_id: UUID,
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    """Remove a member from an organization (cannot remove organization owner)."""
    await _require_org_permission(db, user, org_id, Permission.ORG_MANAGE_MEMBERS)

    org_result = await db.execute(select(Organization).where(Organization.id == org_id))
    org = org_result.scalar_one()
    if org.owner_id == member_user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove the organization owner",
        )

    result = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == member_user_id,
        )
    )
    member = result.scalar_one_or_none()
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization member not found",
        )

    member_id = member.id
    await db.delete(member)
    await db.flush()

    await record_audit_event(
        db,
        organization_id=org_id,
        user_id=user.id,
        event_type=AuditEventType.USER_DELETED,
        resource_type="organization_member",
        resource_id=member_id,
        action="remove_member",
        description=f"Removed user {member_user_id} from organization",
        metadata={"member_user_id": str(member_user_id)},
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return MessageResponse(message="Member removed successfully")
