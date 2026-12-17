"""Integration tests for Stage 0/1: models, auth, refresh rotation, RBAC, and tenant isolation."""

from datetime import datetime, timezone

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import configure_mappers

from app.core.database import Base
from app.models.audit import AuditEvent
from app.models.user import User


def test_all_models_configure_cleanly():
    """Verify every SQLAlchemy model mapper and relationship compiles without errors."""
    configure_mappers()
    expected_tables = {
        "users",
        "refresh_tokens",
        "organizations",
        "organization_members",
        "documents",
        "document_versions",
        "extracted_fields",
        "reconciliation_rules",
        "reconciliation_cases",
        "investigation_cases",
        "investigation_hypotheses",
        "agent_executions",
        "investigation_events",
        "evidence_debt_items",
        "evidence_claims",
        "evidence_links",
        "contradictions",
        "repair_simulations",
        "repair_applications",
        "blockchain_records",
        "blockchain_contracts",
        "blockchain_transactions",
        "model_versions",
        "model_evaluations",
        "training_runs",
        "dataset_versions",
        "audit_events",
    }
    assert expected_tables.issubset(set(Base.metadata.tables.keys()))


@pytest.mark.asyncio
async def test_health_endpoints(client: AsyncClient):
    res = await client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

    db_res = await client.get("/health/db")
    assert db_res.status_code == 200
    assert db_res.json()["database"] == "connected"


@pytest.mark.asyncio
async def test_register_login_and_duplicate_email(client: AsyncClient, db_session: AsyncSession):
    reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "Alice@Example.com",
            "password": "StrongPassword123!",
            "full_name": "Alice Admin",
            "organization_name": "Acme Finance",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["user"]["email"] == "alice@example.com"
    assert data["tokens"]["token_type"] == "bearer"
    access_token = data["tokens"]["access_token"]

    # Duplicate email (case-insensitive)
    dup = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "alice@example.com",
            "password": "StrongPassword123!",
            "full_name": "Alice Dup",
        },
    )
    assert dup.status_code == 409

    # Audit event created for org registration
    audit_res = await db_session.execute(select(AuditEvent))
    events = audit_res.scalars().all()
    assert len(events) == 1
    assert events[0].event_type == "organization_created"

    # /auth/me works with Bearer token
    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access_token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "alice@example.com"

    # Login with valid password succeeds
    login_ok = await client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "StrongPassword123!"},
    )
    assert login_ok.status_code == 200


@pytest.mark.asyncio
async def test_invalid_email_rejected(client: AsyncClient):
    res = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "not-an-email",
            "password": "StrongPassword123!",
            "full_name": "Bad Email",
        },
    )
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_account_lockout_after_failed_logins(client: AsyncClient):
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "lock@example.com",
            "password": "ValidPassword123!",
            "full_name": "Lock User",
        },
    )

    for _ in range(5):
        bad = await client.post(
            "/api/v1/auth/login",
            json={"email": "lock@example.com", "password": "WrongPassword!"},
        )
        assert bad.status_code == 401

    locked = await client.post(
        "/api/v1/auth/login",
        json={"email": "lock@example.com", "password": "ValidPassword123!"},
    )
    assert locked.status_code == 423


@pytest.mark.asyncio
async def test_refresh_rotation_logout_and_password_change(client: AsyncClient):
    reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "rot@example.com",
            "password": "OldPassword123!",
            "full_name": "Rot User",
        },
    )
    old_refresh = reg.json()["tokens"]["refresh_token"]
    access = reg.json()["tokens"]["access_token"]

    # Rotate refresh token
    rotated = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh},
    )
    assert rotated.status_code == 200
    new_refresh = rotated.json()["refresh_token"]
    assert new_refresh != old_refresh

    # Old refresh token cannot be reused
    reused = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh},
    )
    assert reused.status_code == 401

    # Password change revokes new_refresh too
    ch = await client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "OldPassword123!", "new_password": "NewPassword456!"},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert ch.status_code == 200

    after_change = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": new_refresh},
    )
    assert after_change.status_code == 401

    # New password logs in; logout revokes that token
    login_new = await client.post(
        "/api/v1/auth/login",
        json={"email": "rot@example.com", "password": "NewPassword456!"},
    )
    assert login_new.status_code == 200
    fresh_refresh = login_new.json()["tokens"]["refresh_token"]

    out = await client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": fresh_refresh},
    )
    assert out.status_code == 200

    after_logout = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": fresh_refresh},
    )
    assert after_logout.status_code == 401


@pytest.mark.asyncio
async def test_rbac_and_tenant_isolation(client: AsyncClient):
    # Register Org A admin (Alice)
    a_reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "alice@orga.com",
            "password": "PasswordA123!",
            "full_name": "Alice A",
            "organization_name": "Org A",
        },
    )
    a_token = a_reg.json()["tokens"]["access_token"]
    a_headers = {"Authorization": f"Bearer {a_token}"}

    # Register Org B admin (Bob)
    b_reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "bob@orgb.com",
            "password": "PasswordB123!",
            "full_name": "Bob B",
            "organization_name": "Org B",
        },
    )
    b_token = b_reg.json()["tokens"]["access_token"]
    b_user_id = b_reg.json()["user"]["id"]
    b_headers = {"Authorization": f"Bearer {b_token}"}

    # Register standalone user (Eve) who will be added to Org A as viewer
    v_reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "viewer@orga.com",
            "password": "PasswordV123!",
            "full_name": "Vera Viewer",
        },
    )
    v_token = v_reg.json()["tokens"]["access_token"]
    v_headers = {"Authorization": f"Bearer {v_token}"}

    org_a_id = (await client.get("/api/v1/organizations/", headers=a_headers)).json()[0]["id"]
    org_b_id = (await client.get("/api/v1/organizations/", headers=b_headers)).json()[0]["id"]

    # Cross-tenant isolation checks
    assert (await client.get(f"/api/v1/organizations/{org_b_id}", headers=a_headers)).status_code == 403
    assert (await client.get(f"/api/v1/organizations/{org_b_id}/members", headers=a_headers)).status_code == 403
    assert (
        await client.get(
            f"/api/v1/users/{b_user_id}",
            headers={**a_headers, "X-Organization-ID": org_a_id},
        )
    ).status_code == 404
    assert (
        await client.get(
            "/api/v1/users/",
            headers={**a_headers, "X-Organization-ID": org_b_id},
        )
    ).status_code == 403

    # Alice (org_admin) cannot assign super_admin
    escalate = await client.post(
        f"/api/v1/organizations/{org_a_id}/members",
        headers=a_headers,
        json={"email": "viewer@orga.com", "role": "super_admin"},
    )
    assert escalate.status_code == 403

    # Alice adds Vera as viewer
    invite = await client.post(
        f"/api/v1/organizations/{org_a_id}/members",
        headers=a_headers,
        json={"email": "viewer@orga.com", "role": "viewer"},
    )
    assert invite.status_code == 201
    assert invite.json()["role"] == "viewer"

    # Viewer permissions reflect real DB role (NOT hardcoded org_admin)
    perms = await client.get(
        "/api/v1/auth/permissions",
        headers={**v_headers, "X-Organization-ID": org_a_id},
    )
    assert perms.status_code == 200
    assert perms.json()["roles"] == ["viewer"]
    assert "org:update" not in perms.json()["permissions"]
    assert "org:read" in perms.json()["permissions"]

    # Viewer CAN read Org A, CANNOT update Org A or add members
    assert (await client.get(f"/api/v1/organizations/{org_a_id}", headers=v_headers)).status_code == 200
    assert (
        await client.patch(
            f"/api/v1/organizations/{org_a_id}",
            headers=v_headers,
            json={"display_name": "Hacked Name"},
        )
    ).status_code == 403
    assert (
        await client.post(
            f"/api/v1/organizations/{org_a_id}/members",
            headers=v_headers,
            json={"email": "bob@orgb.com", "role": "viewer"},
        )
    ).status_code == 403

    # Alice promotes Vera to accountant
    v_user_id = v_reg.json()["user"]["id"]
    promote = await client.patch(
        f"/api/v1/organizations/{org_a_id}/members/{v_user_id}",
        headers=a_headers,
        json={"role": "accountant"},
    )
    assert promote.status_code == 200
    assert promote.json()["role"] == "accountant"

    # Owner cannot be removed
    a_user_id = a_reg.json()["user"]["id"]
    rm_owner = await client.delete(
        f"/api/v1/organizations/{org_a_id}/members/{a_user_id}",
        headers=a_headers,
    )
    assert rm_owner.status_code == 400
