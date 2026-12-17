"""SHOMEI AI - Audit Logging Service"""

from typing import Any, Dict, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditEvent
from app.schemas.audit import AuditEventType, AuditSeverity


async def record_audit_event(
    db: AsyncSession,
    *,
    organization_id: UUID,
    event_type: AuditEventType,
    resource_type: str,
    resource_id: UUID,
    action: str,
    description: str,
    user_id: Optional[UUID] = None,
    severity: AuditSeverity = AuditSeverity.INFO,
    metadata: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> AuditEvent:
    """Persist an immutable audit event in the current transaction."""
    event = AuditEvent(
        organization_id=organization_id,
        user_id=user_id,
        event_type=event_type.value,
        severity=severity.value,
        resource_type=resource_type,
        resource_id=resource_id,
        action=action,
        description=description,
        event_metadata=metadata or {},
        ip_address=ip_address,
        user_agent=user_agent,
    )
    db.add(event)
    await db.flush()
    return event
