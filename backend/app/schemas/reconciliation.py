"""SHOMEI AI - Reconciliation Schemas"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class ReconciliationType(str, Enum):
    """Reconciliation type enumeration."""
    INVOICE_TO_PO = "invoice_to_po"
    INVOICE_TO_GRN = "invoice_to_grn"
    INVOICE_TO_BANK = "invoice_to_bank"
    INVOICE_TO_GST = "invoice_to_gst"
    PO_TO_GRN = "po_to_grn"
    PAYMENT_TO_INVOICE = "payment_to_invoice"
    CREDIT_NOTE_TO_INVOICE = "credit_note_to_invoice"
    FULL_CYCLE = "full_cycle"


class ReconciliationStatus(str, Enum):
    """Reconciliation case status."""
    PENDING = "pending"
    MATCHED = "matched"
    PARTIAL_MATCH = "partial_match"
    MISMATCH = "mismatch"
    UNMATCHED = "unmatched"
    UNDER_INVESTIGATION = "under_investigation"
    RESOLVED = "resolved"
    APPROVED = "approved"
    REJECTED = "rejected"


class MismatchType(str, Enum):
    """Mismatch type enumeration."""
    AMOUNT_MISMATCH = "amount_mismatch"
    QUANTITY_MISMATCH = "quantity_mismatch"
    DATE_MISMATCH = "date_mismatch"
    VENDOR_MISMATCH = "vendor_mismatch"
    TAX_MISMATCH = "tax_mismatch"
    MISSING_DOCUMENT = "missing_document"
    DUPLICATE_TRANSACTION = "duplicate_transaction"
    PARTIAL_PAYMENT = "partial_payment"
    CURRENCY_MISMATCH = "currency_mismatch"
    ROUNDING_DIFFERENCE = "rounding_difference"


class ReconciliationRuleBase(BaseModel):
    """Base reconciliation rule schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    reconciliation_type: ReconciliationType
    field_mappings: Dict[str, str] = Field(default_factory=dict)
    tolerance_amount: Decimal = Field(default=Decimal("0.01"), ge=0)
    tolerance_percentage: Decimal = Field(default=Decimal("0.0"), ge=0, le=100)
    is_active: bool = True
    priority: int = Field(default=0, ge=0)


class ReconciliationRuleCreate(ReconciliationRuleBase):
    """Reconciliation rule creation request."""
    pass


class ReconciliationRuleUpdate(BaseModel):
    """Reconciliation rule update request."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    field_mappings: Optional[Dict[str, str]] = None
    tolerance_amount: Optional[Decimal] = Field(None, ge=0)
    tolerance_percentage: Optional[Decimal] = Field(None, ge=0, le=100)
    is_active: Optional[bool] = None
    priority: Optional[int] = Field(None, ge=0)


class ReconciliationRuleResponse(ReconciliationRuleBase):
    """Reconciliation rule response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: datetime


class MismatchDetail(BaseModel):
    """Mismatch detail."""
    mismatch_type: MismatchType
    field_name: str
    expected_value: Any
    actual_value: Any
    difference: Optional[Decimal] = None
    description: str
    severity: str = Field(default="medium", pattern="^(low|medium|high|critical)$")


class ReconciliationMatch(BaseModel):
    """Reconciliation match result."""
    source_document_id: UUID
    target_document_id: UUID
    match_score: Decimal = Field(..., ge=0, le=1)
    status: ReconciliationStatus
    mismatches: List[MismatchDetail] = Field(default_factory=list)
    matched_fields: List[str] = Field(default_factory=list)
    matched_amount: Optional[Decimal] = None


class ReconciliationCaseBase(BaseModel):
    """Base reconciliation case schema."""
    reconciliation_type: ReconciliationType
    source_document_id: UUID
    target_document_id: Optional[UUID] = None


class ReconciliationCaseCreate(ReconciliationCaseBase):
    """Reconciliation case creation request."""
    rule_id: Optional[UUID] = None


class ReconciliationCaseUpdate(BaseModel):
    """Reconciliation case update request."""
    status: Optional[ReconciliationStatus] = None
    assigned_to: Optional[UUID] = None
    resolution_notes: Optional[str] = None


class ReconciliationCaseResponse(ReconciliationCaseBase):
    """Reconciliation case response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    rule_id: Optional[UUID] = None
    status: ReconciliationStatus
    match_score: Optional[Decimal] = None
    matched_amount: Optional[Decimal] = None
    mismatches: List[MismatchDetail] = Field(default_factory=list)
    assigned_to: Optional[UUID] = None
    resolved_by: Optional[UUID] = None
    resolution_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None


class ReconciliationRunRequest(BaseModel):
    """Reconciliation run request."""
    reconciliation_type: Optional[ReconciliationType] = None
    rule_ids: Optional[List[UUID]] = None
    document_ids: Optional[List[UUID]] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    vendor_ids: Optional[List[UUID]] = None
    force_rerun: bool = False


class ReconciliationRunResponse(BaseModel):
    """Reconciliation run response."""
    run_id: UUID
    total_cases: int
    matched: int
    partial_matches: int
    mismatches: int
    unmatched: int
    processing_time_ms: int
    created_at: datetime


class ReconciliationSummary(BaseModel):
    """Reconciliation summary for dashboard."""
    total_cases: int
    by_status: Dict[str, int]
    total_mismatch_amount: Decimal
    by_type: Dict[str, int]
    recent_cases: List[ReconciliationCaseResponse]