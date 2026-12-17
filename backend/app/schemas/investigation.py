"""SHOMEI AI - Investigation Schemas"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class InvestigationPriority(str, Enum):
    """Investigation priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class InvestigationStatus(str, Enum):
    """Investigation status."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    AGENT_RUNNING = "agent_running"
    AWAITING_EVIDENCE = "awaiting_evidence"
    AWAITING_APPROVAL = "awaiting_approval"
    RESOLVED = "resolved"
    CLOSED = "closed"
    REJECTED = "rejected"


class HypothesisType(str, Enum):
    """Hypothesis type for investigation."""
    MISSING_CREDIT_NOTE = "missing_credit_note"
    DUPLICATE_INVOICE = "duplicate_invoice"
    PARTIAL_PAYMENT = "partial_payment"
    VENDOR_ERROR = "vendor_error"
    DATA_ENTRY_ERROR = "data_entry_error"
    TAX_CALCULATION_ERROR = "tax_calculation_error"
    CURRENCY_CONVERSION_ERROR = "currency_conversion_error"
    TIMING_DIFFERENCE = "timing_difference"
    UNKNOWN = "unknown"


class EvidenceStrength(str, Enum):
    """Evidence strength assessment."""
    STRONG = "strong"
    MODERATE = "moderate"
    WEAK = "weak"
    CONFLICTING = "conflicting"
    MISSING = "missing"


class InvestigationCaseBase(BaseModel):
    """Base investigation case schema."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    reconciliation_case_id: UUID
    priority: InvestigationPriority = InvestigationPriority.MEDIUM
    mismatch_amount: Decimal = Field(..., ge=0)


class InvestigationCaseCreate(InvestigationCaseBase):
    """Investigation case creation request."""
    pass


class InvestigationCaseUpdate(BaseModel):
    """Investigation case update request."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[InvestigationStatus] = None
    priority: Optional[InvestigationPriority] = None
    assigned_to: Optional[UUID] = None
    resolution_summary: Optional[str] = None


class InvestigationCaseResponse(InvestigationCaseBase):
    """Investigation case response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    status: InvestigationStatus
    assigned_to: Optional[UUID] = None
    created_by: UUID
    resolved_by: Optional[UUID] = None
    resolution_summary: Optional[str] = None
    evidence_completeness: Optional[Decimal] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None


class InvestigationHypothesisBase(BaseModel):
    """Base investigation hypothesis schema."""
    hypothesis_type: HypothesisType
    title: str = Field(..., min_length=1, max_length=255)
    description: str
    supporting_evidence: List[str] = Field(default_factory=list)
    contradicting_evidence: List[str] = Field(default_factory=list)
    probability: Decimal = Field(default=Decimal("0.5"), ge=0, le=1)
    is_primary: bool = False


class InvestigationHypothesisCreate(InvestigationHypothesisBase):
    """Investigation hypothesis creation request."""
    investigation_case_id: UUID


class InvestigationHypothesisResponse(InvestigationHypothesisBase):
    """Investigation hypothesis response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    investigation_case_id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    evaluated_at: Optional[datetime] = None


class AgentExecutionBase(BaseModel):
    """Base agent execution schema."""
    agent_name: str
    input_data: Dict[str, Any]
    output_data: Optional[Dict[str, Any]] = None
    status: str = "pending"
    error: Optional[str] = None
    execution_time_ms: Optional[int] = None


class AgentExecutionResponse(AgentExecutionBase):
    """Agent execution response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    investigation_case_id: UUID
    started_at: datetime
    completed_at: Optional[datetime] = None


class InvestigationEventBase(BaseModel):
    """Base investigation event schema."""
    event_type: str
    description: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class InvestigationEventResponse(InvestigationEventBase):
    """Investigation event response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    investigation_case_id: UUID
    user_id: Optional[UUID] = None
    agent_execution_id: Optional[UUID] = None
    created_at: datetime


class EvidenceDebtItem(BaseModel):
    """Evidence debt item."""
    evidence_type: str
    description: str
    expected_source: str
    actual_source: Optional[str] = None
    strength: EvidenceStrength
    reason_missing: Optional[str] = None
    next_best_action: Optional[str] = None
    priority: int = Field(default=0, ge=0)


class EvidenceDebtResponse(BaseModel):
    """Evidence debt response."""
    investigation_case_id: UUID
    total_items: int
    missing_count: int
    weak_count: int
    conflicting_count: int
    completeness_score: Decimal
    items: List[EvidenceDebtItem]