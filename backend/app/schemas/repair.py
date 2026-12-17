"""SHOMEI AI - Repair Sandbox Schemas"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class RepairStatus(str, Enum):
    """Repair simulation status."""
    DRAFT = "draft"
    SIMULATED = "simulated"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    APPLIED = "applied"
    FAILED = "failed"


class CorrectionType(str, Enum):
    """Correction type."""
    AMOUNT_CORRECTION = "amount_correction"
    QUANTITY_CORRECTION = "quantity_correction"
    DATE_CORRECTION = "date_correction"
    VENDOR_CORRECTION = "vendor_correction"
    TAX_CORRECTION = "tax_correction"
    DOCUMENT_ADDITION = "document_addition"
    DOCUMENT_REMOVAL = "document_removal"
    TRANSACTION_SPLIT = "transaction_split"
    TRANSACTION_MERGE = "transaction_merge"


class RepairSimulationBase(BaseModel):
    """Base repair simulation schema."""
    title: str = Field(..., min_length=1, max_length=255)
    description: str
    investigation_case_id: UUID
    correction_type: CorrectionType
    original_values: Dict[str, Any]
    proposed_values: Dict[str, Any]
    affected_documents: List[UUID] = Field(default_factory=list)
    affected_transactions: List[UUID] = Field(default_factory=list)
    financial_impact: Decimal = Field(default=Decimal("0"))
    accounting_validation: Dict[str, Any] = Field(default_factory=dict)


class RepairSimulationCreate(RepairSimulationBase):
    """Repair simulation creation request."""
    pass


class RepairSimulationUpdate(BaseModel):
    """Repair simulation update request."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    proposed_values: Optional[Dict[str, Any]] = None
    status: Optional[RepairStatus] = None
    reviewer_notes: Optional[str] = None


class RepairSimulationResponse(RepairSimulationBase):
    """Repair simulation response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    status: RepairStatus
    created_by: UUID
    reviewed_by: Optional[UUID] = None
    approved_by: Optional[UUID] = None
    reviewer_notes: Optional[str] = None
    validation_errors: List[str] = Field(default_factory=list)
    validation_warnings: List[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    simulated_at: Optional[datetime] = None
    reviewed_at: Optional[datetime] = None
    approved_at: Optional[datetime] = None


class AccountingValidationResult(BaseModel):
    """Accounting validation result."""
    is_valid: bool
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    checks_performed: List[str] = Field(default_factory=list)
    debit_credit_balance: bool = True
    tax_consistency: bool = True
    period_consistency: bool = True


class RepairComparison(BaseModel):
    """Comparison between repair simulations."""
    simulation_id: UUID
    title: str
    financial_impact: Decimal
    validation_result: AccountingValidationResult
    affected_records_count: int
    risk_level: str = Field(pattern="^(low|medium|high)$")


class RepairApprovalRequest(BaseModel):
    """Repair approval request."""
    simulation_id: UUID
    action: str = Field(..., pattern="^(approve|reject)$")
    notes: Optional[str] = None


class RepairApplicationResult(BaseModel):
    """Result of applying a repair."""
    success: bool
    applied_changes: List[Dict[str, Any]] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    blockchain_tx_hash: Optional[str] = None
    passport_id: Optional[UUID] = None