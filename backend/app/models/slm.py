"""SHOMEI AI - SLM Lab Models"""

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
    Numeric,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.types import GUID, JSONType


class ModelVersion(Base):
    """Fine-tuned SLM model version registry."""
    __tablename__ = "model_versions"

    id: Mapped[UUID] = mapped_column(GUID, primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(
        GUID, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_by: Mapped[UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="SET NULL"), nullable=False
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    base_model: Mapped[str] = mapped_column(String(255), nullable=False)
    task: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="training", nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    dataset_version: Mapped[str] = mapped_column(String(100), nullable=False)
    lora_r: Mapped[int] = mapped_column(Integer, default=16, nullable=False)
    lora_alpha: Mapped[int] = mapped_column(Integer, default=32, nullable=False)
    lora_dropout: Mapped[float] = mapped_column(Numeric(4, 3), default=Decimal("0.1"), nullable=False)
    training_epochs: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    learning_rate: Mapped[float] = mapped_column(Numeric(12, 8), default=Decimal("0.0002"), nullable=False)
    batch_size: Mapped[int] = mapped_column(Integer, default=4, nullable=False)
    quantization: Mapped[str] = mapped_column(String(20), default="4bit", nullable=False)

    model_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    adapter_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deployed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="model_versions", lazy="selectin")
    creator: Mapped["User"] = relationship(lazy="selectin")
    evaluations: Mapped[List["ModelEvaluation"]] = relationship(
        back_populates="model_version", lazy="selectin", cascade="all, delete-orphan"
    )
    training_runs: Mapped[List["TrainingRun"]] = relationship(
        back_populates="model_version", lazy="selectin", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_model_versions_org_status", "organization_id", "status"),
    )

    def __repr__(self) -> str:
        return f"<ModelVersion(id={self.id}, name={self.name}, version={self.version})>"


class ModelEvaluation(Base):
    """Evaluation run metrics for a fine-tuned SLM version."""
    __tablename__ = "model_evaluations"

    id: Mapped[UUID] = mapped_column(GUID, primary_key=True, default=uuid4)
    model_version_id: Mapped[UUID] = mapped_column(
        GUID, ForeignKey("model_versions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    evaluated_by: Mapped[UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="SET NULL"), nullable=False
    )

    dataset_name: Mapped[str] = mapped_column(String(255), nullable=False)
    dataset_version: Mapped[str] = mapped_column(String(100), nullable=False)
    split: Mapped[str] = mapped_column(String(30), default="test", nullable=False)

    metrics: Mapped[Dict[str, Any]] = mapped_column(JSONType, default=dict, nullable=False)
    per_class_metrics: Mapped[Dict[str, Any]] = mapped_column(JSONType, default=dict, nullable=False)
    sample_predictions: Mapped[List[Dict[str, Any]]] = mapped_column(JSONType, default=list, nullable=False)

    inference_latency_ms: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 3), nullable=True)
    model_size_mb: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 3), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # Relationships
    model_version: Mapped["ModelVersion"] = relationship(back_populates="evaluations", lazy="selectin")
    evaluator: Mapped["User"] = relationship(lazy="selectin")


class TrainingRun(Base):
    """Training run state and loss history for an SLM model version."""
    __tablename__ = "training_runs"

    id: Mapped[UUID] = mapped_column(GUID, primary_key=True, default=uuid4)
    model_version_id: Mapped[UUID] = mapped_column(
        GUID, ForeignKey("model_versions.id", ondelete="CASCADE"), nullable=False, index=True
    )

    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)
    current_epoch: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_epochs: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    train_loss: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 6), nullable=True)
    val_loss: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 6), nullable=True)
    train_metrics: Mapped[Dict[str, Any]] = mapped_column(JSONType, default=dict, nullable=False)
    val_metrics: Mapped[Dict[str, Any]] = mapped_column(JSONType, default=dict, nullable=False)
    logs: Mapped[List[str]] = mapped_column(JSONType, default=list, nullable=False)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    model_version: Mapped["ModelVersion"] = relationship(back_populates="training_runs", lazy="selectin")


class DatasetVersion(Base):
    """Versioned dataset metadata for SLM training and evaluation."""
    __tablename__ = "dataset_versions"

    id: Mapped[UUID] = mapped_column(GUID, primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(
        GUID, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_by: Mapped[UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="SET NULL"), nullable=False
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    version: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    task: Mapped[str] = mapped_column(String(100), nullable=False)
    total_samples: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    train_samples: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    val_samples: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    test_samples: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    dataset_schema: Mapped[Dict[str, Any]] = mapped_column("schema", JSONType, default=dict, nullable=False)
    source: Mapped[str] = mapped_column(String(50), default="synthetic", nullable=False)
    is_validated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    file_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship(lazy="selectin")
    creator: Mapped["User"] = relationship(lazy="selectin")
