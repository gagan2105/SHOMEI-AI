"""SHOMEI AI - Audit Schemas"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class AuditEventType(str, Enum):
    """Audit event types."""
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    ROLE_CHANGED = "role_changed"
    ORGANIZATION_CREATED = "organization_created"
    ORGANIZATION_UPDATED = "organization_updated"
    DOCUMENT_UPLOADED = "document_uploaded"
    DOCUMENT_PROCESSED = "document_processed"
    DOCUMENT_DELETED = "document_deleted"
    RECONCILIATION_RUN = "reconciliation_run"
    RECONCILIATION_CASE_CREATED = "reconciliation_case_created"
    RECONCILIATION_CASE_UPDATED = "reconciliation_case_updated"
    INVESTIGATION_CREATED = "investigation_created"
    INVESTIGATION_UPDATED = "investigation_updated"
    INVESTIGATION_AGENT_RUN = "investigation_agent_run"
    EVIDENCE_ADDED = "evidence_added"
    EVIDENCE_UPDATED = "evidence_updated"
    CONTRADICTION_DETECTED = "contradiction_detected"
    CONTRADICTION_RESOLVED = "contradiction_resolved"
    REPAIR_SIMULATED = "repair_simulated"
    REPAIR_APPROVED = "repair_approved"
    REPAIR_REJECTED = "repair_rejected"
    REPAIR_APPLIED = "repair_applied"
    BLOCKCHAIN_REGISTERED = "blockchain_registered"
    BLOCKCHAIN_VERIFIED = "blockchain_verified"
    APPROVAL_PROOF_RECORDED = "approval_proof_recorded"
    MODEL_TRAINED = "model_trained"
    MODEL_DEPLOYED = "model_deployed"
    SETTINGS_CHANGED = "settings_changed"
    EXPORT_GENERATED = "export_generated"


class AuditSeverity(str, Enum):
    """Audit event severity."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AuditEventBase(BaseModel):
    """Base audit event schema."""
    event_type: AuditEventType
    severity: AuditSeverity = AuditSeverity.INFO
    resource_type: str
    resource_id: UUID
    action: str
    description: str
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        validation_alias=AliasChoices("event_metadata", "metadata"),
    )
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class AuditEventCreate(AuditEventBase):
    """Audit event creation request."""
    user_id: Optional[UUID] = None
    organization_id: UUID


class AuditEventResponse(AuditEventBase):
    """Audit event response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: Optional[UUID] = None
    organization_id: UUID
    created_at: datetime


class AuditLogQuery(BaseModel):
    """Audit log query parameters."""
    event_types: Optional[List[AuditEventType]] = None
    severities: Optional[List[AuditSeverity]] = None
    user_id: Optional[UUID] = None
    resource_type: Optional[str] = None
    resource_id: Optional[UUID] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    search: Optional[str] = None


class AuditReportRequest(BaseModel):
    """Audit report generation request."""
    date_from: datetime
    date_to: datetime
    event_types: Optional[List[AuditEventType]] = None
    format: str = Field(default="json", pattern="^(json|csv|pdf)$")
    include_metadata: bool = True


class AuditReportResponse(BaseModel):
    """Audit report response."""
    report_id: UUID
    status: str
    generated_at: datetime
    date_from: datetime
    date_to: datetime
    total_events: int
    download_url: Optional[str] = None
    expires_at: Optional[datetime] = None


class AuditStatistics(BaseModel):
    """Audit statistics for dashboard."""
    total_events: int
    by_type: Dict[str, int]
    by_severity: Dict[str, int]
    by_user: Dict[str, int]
    by_resource_type: Dict[str, int]
    recent_critical_events: List[AuditEventResponse]