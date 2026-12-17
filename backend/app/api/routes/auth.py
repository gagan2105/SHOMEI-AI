"""SHOMEI AI - Authentication Routes"""

import re
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user, get_permission_context
from app.core.config import settings
from app.core.database import get_db
from app.core.permissions import PermissionContext, Role
from app.core.security import (
    create_token_pair,
    decode_token,
    get_password_hash,
    get_token_expiry,
    hash_token,
    verify_password,
)
from app.models.organization import Organization, OrganizationMember
from app.models.user import RefreshToken, User
from app.schemas.audit import AuditEventType
from app.schemas.auth import (
    AuthResponse,
    LoginRequest,
    PasswordChangeRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.schemas.base import MessageResponse
from app.services.audit import record_audit_event

router = APIRouter()

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_MINUTES = 15


def _as_utc(dt: datetime) -> datetime:
    """Normalize naive datetimes (e.g. SQLite) to UTC-aware datetimes."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _slugify(name: str) -> str:
    """Create a URL-safe slug from an organization name."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return slug or f"org-{uuid4().hex[:8]}"


def _set_auth_cookies(response: Response, tokens: Dict[str, str]) -> None:
    """Set httpOnly authentication cookies."""
    response.set_cookie(
        key=settings.ACCESS_TOKEN_COOKIE_NAME,
        value=tokens["access_token"],
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
        max_age=settings.JWT_EXPIRE_MINUTES * 60,
    )
    response.set_cookie(
        key=settings.REFRESH_TOKEN_COOKIE_NAME,
        value=tokens["refresh_token"],
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
        max_age=settings.JWT_REFRESH_EXPIRE_DAYS * 86400,
    )


def _clear_auth_cookies(response: Response) -> None:
    """Clear authentication cookies."""
    response.delete_cookie(key=settings.ACCESS_TOKEN_COOKIE_NAME)
    response.delete_cookie(key=settings.REFRESH_TOKEN_COOKIE_NAME)


async def _issue_tokens(
    db: AsyncSession,
    user: User,
    request: Request,
    response: Response,
) -> TokenResponse:
    """Create a JWT pair, persist the hashed refresh token, and set cookies."""
    pair = create_token_pair(subject=str(user.id))
    refresh_payload = decode_token(pair["refresh_token"])
    expires_at = get_token_expiry(pair["refresh_token"]) or (
        datetime.now(timezone.utc) + timedelta(days=settings.JWT_REFRESH_EXPIRE_DAYS)
    )

    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_token(pair["refresh_token"]),
            jti=refresh_payload["jti"],
            expires_at=expires_at,
            user_agent=request.headers.get("user-agent"),
            ip_address=request.client.host if request.client else None,
        )
    )
    await db.flush()

    _set_auth_cookies(response, pair)
    return TokenResponse(
        access_token=pair["access_token"],
        refresh_token=pair["refresh_token"],
        token_type="bearer",
        expires_in=settings.JWT_EXPIRE_MINUTES * 60,
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> AuthResponse:
    """Register a new user and optionally create their initial organization."""
    existing = await db.execute(select(User).where(User.email == payload.email))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    user = User(
        email=payload.email,
        password_hash=get_password_hash(payload.password),
        full_name=payload.full_name.strip(),
    )
    db.add(user)
    await db.flush()

    if payload.organization_name:
        base_slug = _slugify(payload.organization_name)
        slug = base_slug
        slug_check = await db.execute(select(Organization.id).where(Organization.slug == slug))
        if slug_check.scalar_one_or_none() is not None:
            slug = f"{base_slug}-{uuid4().hex[:6]}"

        org = Organization(
            name=payload.organization_name.strip(),
            display_name=payload.organization_name.strip(),
            slug=slug,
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
            description=f"Organization '{org.name}' created during user registration",
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )

    tokens = await _issue_tokens(db, user, request, response)
    return AuthResponse(user=UserResponse.model_validate(user), tokens=tokens)


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> AuthResponse:
    """Authenticate with email and password and issue a JWT token pair."""
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    if user.locked_until and _as_utc(user.locked_until) > now:
        raise HTTPException(
            status_code=status.HTTP_423_LOCKED,
            detail="Account is temporarily locked due to failed login attempts",
        )

    if not verify_password(payload.password, user.password_hash):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= MAX_FAILED_ATTEMPTS:
            user.locked_until = now + timedelta(minutes=LOCKOUT_MINUTES)
        # Explicitly commit so get_db()'s exception rollback doesn't discard lockout state
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login = now
    await db.flush()

    tokens = await _issue_tokens(db, user, request, response)
    return AuthResponse(user=UserResponse.model_validate(user), tokens=tokens)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_tokens(
    request: Request,
    response: Response,
    payload: Optional[RefreshTokenRequest] = None,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Rotate a valid refresh token and return a fresh token pair."""
    raw_token = (
        payload.refresh_token
        if payload and payload.refresh_token
        else request.cookies.get(settings.REFRESH_TOKEN_COOKIE_NAME)
    )
    if not raw_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token required",
        )

    try:
        claims = decode_token(raw_token)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    if claims.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    token_hash_value = hash_token(raw_token)
    result = await db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash_value)
    )
    stored = result.scalar_one_or_none()
    now = datetime.now(timezone.utc)

    if stored is None or stored.revoked_at is not None or _as_utc(stored.expires_at) <= now:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been revoked or expired",
        )

    user_result = await db.execute(select(User).where(User.id == stored.user_id))
    user = user_result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or inactive",
        )

    stored.revoked_at = now
    await db.flush()
    return await _issue_tokens(db, user, request, response)


@router.post("/logout", response_model=MessageResponse)
async def logout(
    request: Request,
    response: Response,
    payload: Optional[RefreshTokenRequest] = None,
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    """Revoke the provided refresh token (if any) and clear auth cookies."""
    raw_token = (
        payload.refresh_token
        if payload and payload.refresh_token
        else request.cookies.get(settings.REFRESH_TOKEN_COOKIE_NAME)
    )
    if raw_token:
        token_hash_value = hash_token(raw_token)
        await db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.token_hash == token_hash_value,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=datetime.now(timezone.utc))
        )
    _clear_auth_cookies(response)
    return MessageResponse(message="Logged out successfully")


@router.get("/me", response_model=UserResponse)
async def get_me(user: User = Depends(get_current_user)) -> UserResponse:
    """Return the authenticated user's profile."""
    return UserResponse.model_validate(user)


@router.get("/permissions")
async def get_my_permissions(
    context: PermissionContext = Depends(get_permission_context),
) -> Dict[str, Any]:
    """Return the user's roles and effective permissions for X-Organization-ID."""
    return {
        "user_id": context.user_id,
        "organization_id": context.organization_id,
        "roles": [role.value for role in context.roles],
        "permissions": sorted(perm.value for perm in context.permissions),
    }


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    payload: PasswordChangeRequest,
    response: Response,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    """Change the authenticated user's password and revoke active refresh tokens."""
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )

    user.password_hash = get_password_hash(payload.new_password)
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=datetime.now(timezone.utc))
    )
    await db.flush()
    _clear_auth_cookies(response)
    return MessageResponse(message="Password updated successfully")
