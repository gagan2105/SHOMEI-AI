"""SHOMEI AI - Reconciliation Models"""

import enum
from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4

from sqlalchemy import (
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Text,
    Integer,
    Enum as SQLEnum,
    Numeric,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.types import UUIDType as PG_UUID, JSONType as JSONB


class ReconciliationType(str, enum.Enum):
    """Reconciliation type enumeration."""
    INVOICE_TO_PO = "invoice_to_po"
    INVOICE_TO_GRN = "invoice_to_grn"
    INVOICE_TO_BANK = "invoice_to_bank"
    INVOICE_TO_GST = "invoice_to_gst"
    PO_TO_GRN = "po_to_grn"
    PAYMENT_TO_INVOICE = "payment_to_invoice"
    CREDIT_NOTE_TO_INVOICE = "credit_note_to_invoice"
    FULL_CYCLE = "full_cycle"


class ReconciliationStatus(str, enum.Enum):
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


class MismatchType(str, enum.Enum):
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


class ReconciliationRule(Base):
    """Reconciliation rule model."""
    __tablename__ = "reconciliation_rules"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    created_by: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False)

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reconciliation_type: Mapped[ReconciliationType] = mapped_column(SQLEnum(ReconciliationType), nullable=False, index=True)

    field_mappings: Mapped[Dict[str, str]] = mapped_column(JSONB, default=dict, nullable=False)
    tolerance_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=Decimal("0.01"), nullable=False)
    tolerance_percentage: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.0"), nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="reconciliation_rules", lazy="selectin")
    creator: Mapped["User"] = relationship(lazy="selectin")
    cases: Mapped[List["ReconciliationCase"]] = relationship(back_populates="rule", lazy="selectin")

    __table_args__ = (
        Index("ix_recon_rules_org_type_active", "organization_id", "reconciliation_type", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<ReconciliationRule(id={self.id}, type={self.reconciliation_type}, name={self.name})>"


class ReconciliationCase(Base):
    """Reconciliation case model."""
    __tablename__ = "reconciliation_cases"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    rule_id: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("reconciliation_rules.id", ondelete="SET NULL"), nullable=True, index=True)

    source_document_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    target_document_id: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True, index=True)

    reconciliation_type: Mapped[ReconciliationType] = mapped_column(SQLEnum(ReconciliationType), nullable=False, index=True)
    status: Mapped[ReconciliationStatus] = mapped_column(SQLEnum(ReconciliationStatus), default=ReconciliationStatus.PENDING, nullable=False, index=True)

    match_score: Mapped[Optional[Decimal]] = mapped_column(Numeric(4, 3), nullable=True)
    matched_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)
    mismatches: Mapped[List[Dict[str, Any]]] = mapped_column(JSONB, default=list, nullable=False)
    matched_fields: Mapped[List[str]] = mapped_column(JSONB, default=list, nullable=False)

    assigned_to: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    resolved_by: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    resolution_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="reconciliation_cases", lazy="selectin")
    rule: Mapped[Optional["ReconciliationRule"]] = relationship(back_populates="cases", lazy="selectin")
    source_document: Mapped["Document"] = relationship(
        foreign_keys=[source_document_id],
        back_populates="reconciliation_cases_source",
        lazy="selectin",
    )
    target_document: Mapped[Optional["Document"]] = relationship(
        foreign_keys=[target_document_id],
        back_populates="reconciliation_cases_target",
        lazy="selectin",
    )
    assignee: Mapped[Optional["User"]] = relationship(foreign_keys=[assigned_to], lazy="selectin")
    resolver: Mapped[Optional["User"]] = relationship(foreign_keys=[resolved_by], lazy="selectin")
    investigation_cases: Mapped[List["InvestigationCase"]] = relationship(back_populates="reconciliation_case", lazy="selectin")

    __table_args__ = (
        Index("ix_recon_cases_org_status_type", "organization_id", "status", "reconciliation_type"),
        Index("ix_recon_cases_org_created", "organization_id", "created_at"),
        Index("ix_recon_cases_assignee_status", "assigned_to", "status"),
    )

    def __repr__(self) -> str:
        return f"<ReconciliationCase(id={self.id}, type={self.reconciliation_type}, status={self.status})>"


class ReconciliationRun(Base):
    """Reconciliation run model for batch processing tracking."""
    __tablename__ = "reconciliation_runs"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    initiated_by: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False)

    reconciliation_type: Mapped[Optional[ReconciliationType]] = mapped_column(SQLEnum(ReconciliationType), nullable=True)
    rule_ids: Mapped[List[UUID]] = mapped_column(JSONB, default=list, nullable=False)
    document_ids: Mapped[List[UUID]] = mapped_column(JSONB, default=list, nullable=False)
    date_from: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    date_to: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    vendor_ids: Mapped[List[UUID]] = mapped_column(JSONB, default=list, nullable=False)
    force_rerun: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    total_cases: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    matched_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    partial_match_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    mismatch_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    unmatched_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    processing_time_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship(lazy="selectin")
    initiator: Mapped["User"] = relationship(lazy="selectin")

    __table_args__ = (
        Index("ix_recon_runs_org_status", "organization_id", "status"),
        Index("ix_recon_runs_org_created", "organization_id", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<ReconciliationRun(id={self.id}, status={self.status}, total={self.total_cases})>"