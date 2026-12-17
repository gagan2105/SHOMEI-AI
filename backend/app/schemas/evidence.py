"""SHOMEI AI - Evidence Schemas"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class EvidenceType(str, Enum):
    """Evidence type enumeration."""
    DOCUMENT = "document"
    TRANSACTION = "transaction"
    COMMUNICATION = "communication"
    EXTERNAL_RECORD = "external_record"
    AGENT_FINDING = "agent_finding"
    HUMAN_NOTE = "human_note"


class EvidenceStatus(str, Enum):
    """Evidence status."""
    ACTIVE = "active"
    SUPPERSeded = "superseded"
    CONFLICTING = "conflicting"
    ARCHIVED = "archived"


class EvidenceClaimBase(BaseModel):
    """Base evidence claim schema."""
    claim_type: str
    field_name: str
    claimed_value: Any
    source_document_id: UUID
    source_reference: Optional[str] = None  # page, line, bounding box, etc.
    confidence: Decimal = Field(..., ge=0, le=1)
    extraction_method: str = "ocr_slm"


class EvidenceClaimCreate(EvidenceClaimBase):
    """Evidence claim creation request."""
    pass


class EvidenceClaimResponse(EvidenceClaimBase):
    """Evidence claim response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    status: EvidenceStatus
    validated_by: Optional[UUID] = None
    validated_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class EvidenceLinkBase(BaseModel):
    """Base evidence link schema."""
    source_claim_id: UUID
    target_claim_id: UUID
    relationship_type: str  # supports, contradicts, derives_from, etc.
    strength: Decimal = Field(default=Decimal("0.5"), ge=0, le=1)
    notes: Optional[str] = None


class EvidenceLinkCreate(EvidenceLinkBase):
    """Evidence link creation request."""
    pass


class EvidenceLinkResponse(EvidenceLinkBase):
    """Evidence link response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_by: UUID
    created_at: datetime


class EvidenceGraphNode(BaseModel):
    """Evidence graph node for visualization."""
    id: str
    type: str  # document, transaction, vendor, claim, etc.
    label: str
    data: Dict[str, Any]
    position: Optional[Dict[str, float]] = None


class EvidenceGraphEdge(BaseModel):
    """Evidence graph edge for visualization."""
    id: str
    source: str
    target: str
    type: str
    label: Optional[str] = None
    data: Dict[str, Any]


class EvidenceGraphResponse(BaseModel):
    """Evidence graph response."""
    nodes: List[EvidenceGraphNode]
    edges: List[EvidenceGraphEdge]
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ContradictionBase(BaseModel):
    """Base contradiction schema."""
    field_name: str
    claim_1_id: UUID
    claim_2_id: UUID
    value_1: Any
    value_2: Any
    difference: Optional[Decimal] = None
    severity: str = Field(default="medium", pattern="^(low|medium|high|critical)$")


class ContradictionCreate(ContradictionBase):
    """Contradiction creation request."""
    investigation_case_id: UUID


class ContradictionResponse(ContradictionBase):
    """Contradiction response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    investigation_case_id: UUID
    status: str = "open"  # open, acknowledged, resolved, superseded
    resolution: Optional[str] = None
    resolved_by: Optional[UUID] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class EvidenceSummary(BaseModel):
    """Evidence summary for a case."""
    total_claims: int
    by_type: Dict[str, int]
    by_status: Dict[str, int]
    contradictions_count: int
    completeness_score: Decimal
    strongest_evidence: List[EvidenceClaimResponse]
    weakest_evidence: List[EvidenceClaimResponse]