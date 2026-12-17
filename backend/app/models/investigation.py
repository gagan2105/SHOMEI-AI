"""SHOMEI AI - Investigation Models"""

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
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.types import UUIDType as PG_UUID, JSONType as JSONB


class InvestigationPriority(str, enum.Enum):
    """Investigation priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class InvestigationStatus(str, enum.Enum):
    """Investigation status."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    AGENT_RUNNING = "agent_running"
    AWAITING_EVIDENCE = "awaiting_evidence"
    AWAITING_APPROVAL = "awaiting_approval"
    RESOLVED = "resolved"
    CLOSED = "closed"
    REJECTED = "rejected"


class HypothesisType(str, enum.Enum):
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


class EvidenceStrength(str, enum.Enum):
    """Evidence strength assessment."""
    STRONG = "strong"
    MODERATE = "moderate"
    WEAK = "weak"
    CONFLICTING = "conflicting"
    MISSING = "missing"


class InvestigationCase(Base):
    """Investigation case model."""
    __tablename__ = "investigation_cases"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    reconciliation_case_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("reconciliation_cases.id", ondelete="CASCADE"), nullable=False, index=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    priority: Mapped[InvestigationPriority] = mapped_column(SQLEnum(InvestigationPriority), default=InvestigationPriority.MEDIUM, nullable=False)
    status: Mapped[InvestigationStatus] = mapped_column(SQLEnum(InvestigationStatus), default=InvestigationStatus.OPEN, nullable=False, index=True)

    mismatch_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    evidence_completeness: Mapped[Optional[Decimal]] = mapped_column(Numeric(4, 3), nullable=True)

    assigned_to: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    created_by: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    resolved_by: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    resolution_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="investigation_cases", lazy="selectin")
    reconciliation_case: Mapped["ReconciliationCase"] = relationship(back_populates="investigation_cases", lazy="selectin")
    assignee: Mapped[Optional["User"]] = relationship(foreign_keys=[assigned_to], lazy="selectin")
    creator: Mapped["User"] = relationship(foreign_keys=[created_by], lazy="selectin")
    resolver: Mapped[Optional["User"]] = relationship(foreign_keys=[resolved_by], lazy="selectin")
    hypotheses: Mapped[List["InvestigationHypothesis"]] = relationship(back_populates="investigation_case", lazy="selectin", cascade="all, delete-orphan")
    agent_executions: Mapped[List["AgentExecution"]] = relationship(back_populates="investigation_case", lazy="selectin", cascade="all, delete-orphan")
    events: Mapped[List["InvestigationEvent"]] = relationship(back_populates="investigation_case", lazy="selectin", cascade="all, delete-orphan")
    repair_simulations: Mapped[List["RepairSimulation"]] = relationship(back_populates="investigation_case", lazy="selectin")

    __table_args__ = (
        Index("ix_investigations_org_status_priority", "organization_id", "status", "priority"),
        Index("ix_investigations_org_created", "organization_id", "created_at"),
        Index("ix_investigations_assignee_status", "assigned_to", "status"),
        CheckConstraint("mismatch_amount >= 0", name="ck_investigations_mismatch_positive"),
    )

    def __repr__(self) -> str:
        return f"<InvestigationCase(id={self.id}, title={self.title}, status={self.status})>"


class InvestigationHypothesis(Base):
    """Investigation hypothesis model."""
    __tablename__ = "investigation_hypotheses"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    investigation_case_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("investigation_cases.id", ondelete="CASCADE"), nullable=False, index=True)

    hypothesis_type: Mapped[HypothesisType] = mapped_column(SQLEnum(HypothesisType), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    supporting_evidence: Mapped[List[str]] = mapped_column(JSONB, default=list, nullable=False)
    contradicting_evidence: Mapped[List[str]] = mapped_column(JSONB, default=list, nullable=False)
    probability: Mapped[Decimal] = mapped_column(Numeric(4, 3), default=Decimal("0.5"), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_by: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    evaluated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    investigation_case: Mapped["InvestigationCase"] = relationship(back_populates="hypotheses", lazy="selectin")
    creator: Mapped["User"] = relationship(lazy="selectin")

    __table_args__ = (
        Index("ix_hypotheses_case_primary", "investigation_case_id", "is_primary"),
    )

    def __repr__(self) -> str:
        return f"<InvestigationHypothesis(id={self.id}, type={self.hypothesis_type}, prob={self.probability})>"


class AgentExecution(Base):
    """Agent execution model."""
    __tablename__ = "agent_executions"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    investigation_case_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("investigation_cases.id", ondelete="CASCADE"), nullable=False, index=True)

    agent_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    input_data: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    output_data: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    execution_time_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    executed_by: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    investigation_case: Mapped["InvestigationCase"] = relationship(back_populates="agent_executions", lazy="selectin")
    executed_by_user: Mapped[Optional["User"]] = relationship(back_populates="agent_executions", lazy="selectin")

    __table_args__ = (
        Index("ix_agent_exec_case_status", "investigation_case_id", "status"),
        Index("ix_agent_exec_agent_status", "agent_name", "status"),
    )

    def __repr__(self) -> str:
        return f"<AgentExecution(id={self.id}, agent={self.agent_name}, status={self.status})>"


class InvestigationEvent(Base):
    """Investigation event model for audit trail."""
    __tablename__ = "investigation_events"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    investigation_case_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("investigation_cases.id", ondelete="CASCADE"), nullable=False, index=True)

    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    event_metadata: Mapped[Dict[str, Any]] = mapped_column("metadata", JSONB, default=dict, nullable=False)

    user_id: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    agent_execution_id: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("agent_executions.id", ondelete="SET NULL"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # Relationships
    investigation_case: Mapped["InvestigationCase"] = relationship(back_populates="events", lazy="selectin")
    user: Mapped[Optional["User"]] = relationship(lazy="selectin")
    agent_execution: Mapped[Optional["AgentExecution"]] = relationship(lazy="selectin")

    __table_args__ = (
        Index("ix_investigation_events_case_created", "investigation_case_id", "created_at"),
        Index("ix_investigation_events_type_created", "event_type", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<InvestigationEvent(id={self.id}, type={self.event_type})>"


class EvidenceDebtItem(Base):
    """Evidence debt item model."""
    __tablename__ = "evidence_debt_items"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    investigation_case_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("investigation_cases.id", ondelete="CASCADE"), nullable=False, index=True)

    evidence_type: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    expected_source: Mapped[str] = mapped_column(String(255), nullable=False)
    actual_source: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    strength: Mapped[EvidenceStrength] = mapped_column(SQLEnum(EvidenceStrength), nullable=False)
    reason_missing: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    next_best_action: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    priority: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    investigation_case: Mapped["InvestigationCase"] = relationship(lazy="selectin")

    __table_args__ = (
        Index("ix_evidence_debt_case_priority", "investigation_case_id", "priority"),
    )

    def __repr__(self) -> str:
        return f"<EvidenceDebtItem(id={self.id}, type={self.evidence_type}, strength={self.strength})>"