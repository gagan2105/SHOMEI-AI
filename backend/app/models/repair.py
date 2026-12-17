"""SHOMEI AI - Repair Sandbox Models"""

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
    Enum as SQLEnum,
    Numeric,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.types import UUIDType as PG_UUID, JSONType as JSONB


class RepairStatus(str, enum.Enum):
    """Repair simulation status."""
    DRAFT = "draft"
    SIMULATED = "simulated"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    APPLIED = "applied"
    FAILED = "failed"


class CorrectionType(str, enum.Enum):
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


class RepairSimulation(Base):
    """Repair simulation model."""
    __tablename__ = "repair_simulations"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    investigation_case_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("investigation_cases.id", ondelete="CASCADE"), nullable=False, index=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    correction_type: Mapped[CorrectionType] = mapped_column(SQLEnum(CorrectionType), nullable=False)

    original_values: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    proposed_values: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    affected_documents: Mapped[List[UUID]] = mapped_column(JSONB, default=list, nullable=False)
    affected_transactions: Mapped[List[UUID]] = mapped_column(JSONB, default=list, nullable=False)

    financial_impact: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=Decimal("0"), nullable=False)
    accounting_validation: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)

    status: Mapped[RepairStatus] = mapped_column(SQLEnum(RepairStatus), default=RepairStatus.DRAFT, nullable=False, index=True)

    created_by: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    reviewed_by: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_by: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewer_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    validation_errors: Mapped[List[str]] = mapped_column(JSONB, default=list, nullable=False)
    validation_warnings: Mapped[List[str]] = mapped_column(JSONB, default=list, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    simulated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="repair_simulations", lazy="selectin")
    investigation_case: Mapped["InvestigationCase"] = relationship(back_populates="repair_simulations", lazy="selectin")
    creator: Mapped["User"] = relationship(foreign_keys=[created_by], lazy="selectin")
    reviewer: Mapped[Optional["User"]] = relationship(foreign_keys=[reviewed_by], lazy="selectin")
    approver: Mapped[Optional["User"]] = relationship(foreign_keys=[approved_by], lazy="selectin")

    __table_args__ = (
        Index("ix_repairs_org_status", "organization_id", "status"),
        Index("ix_repairs_case_status", "investigation_case_id", "status"),
    )

    def __repr__(self) -> str:
        return f"<RepairSimulation(id={self.id}, type={self.correction_type}, status={self.status})>"


class RepairApplication(Base):
    """Repair application model - tracks applied repairs."""
    __tablename__ = "repair_applications"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    repair_simulation_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("repair_simulations.id", ondelete="CASCADE"), nullable=False, index=True)

    applied_by: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    blockchain_tx_hash: Mapped[Optional[str]] = mapped_column(String(66), nullable=True)  # 0x + 64 hex chars
    passport_id: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), nullable=True)

    applied_changes: Mapped[List[Dict[str, Any]]] = mapped_column(JSONB, default=list, nullable=False)
    errors: Mapped[List[str]] = mapped_column(JSONB, default=list, nullable=False)

    success: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    applied_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # Relationships
    repair_simulation: Mapped["RepairSimulation"] = relationship(lazy="selectin")
    applier: Mapped["User"] = relationship(lazy="selectin")

    __table_args__ = (
        Index("ix_repair_apps_simulation", "repair_simulation_id"),
    )

    def __repr__(self) -> str:
        return f"<RepairApplication(id={self.id}, simulation_id={self.repair_simulation_id}, success={self.success})>"