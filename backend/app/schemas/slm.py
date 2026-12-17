"""SHOMEI AI - SLM Lab Schemas"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class ModelStatus(str, Enum):
    """Model status."""
    TRAINING = "training"
    READY = "ready"
    DEPLOYED = "deployed"
    ARCHIVED = "archived"
    FAILED = "failed"


class ModelTask(str, Enum):
    """Model training task."""
    DOCUMENT_CLASSIFICATION = "document_classification"
    FIELD_EXTRACTION = "field_extraction"
    MISMATCH_CLASSIFICATION = "mismatch_classification"
    ROOT_CAUSE_PREDICTION = "root_cause_prediction"
    EVIDENCE_SUMMARIZATION = "evidence_summarization"


class ModelVersionBase(BaseModel):
    """Base model version schema."""
    name: str = Field(..., min_length=1, max_length=255)
    base_model: str
    task: ModelTask
    description: Optional[str] = None
    lora_r: int = Field(default=16, ge=1, le=256)
    lora_alpha: int = Field(default=32, ge=1, le=512)
    lora_dropout: float = Field(default=0.1, ge=0, le=1)
    training_epochs: int = Field(default=3, ge=1, le=100)
    learning_rate: float = Field(default=2e-4, gt=0)
    batch_size: int = Field(default=4, ge=1, le=128)
    quantization: str = Field(default="4bit")


class ModelVersionCreate(ModelVersionBase):
    """Model version creation request."""
    dataset_version: str


class ModelVersionUpdate(BaseModel):
    """Model version update request."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[ModelStatus] = None
    is_active: Optional[bool] = None


class ModelVersionResponse(ModelVersionBase):
    """Model version response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    version: str
    status: ModelStatus
    dataset_version: str
    model_path: Optional[str] = None
    adapter_path: Optional[str] = None
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    deployed_at: Optional[datetime] = None


class ModelEvaluationBase(BaseModel):
    """Base model evaluation schema."""
    model_version_id: UUID
    dataset_name: str
    dataset_version: str
    split: str = "test"
    metrics: Dict[str, Decimal] = Field(default_factory=dict)
    per_class_metrics: Dict[str, Dict[str, Decimal]] = Field(default_factory=dict)
    sample_predictions: List[Dict[str, Any]] = Field(default_factory=list)
    inference_latency_ms: Optional[Decimal] = None
    model_size_mb: Optional[Decimal] = None


class ModelEvaluationCreate(ModelEvaluationBase):
    """Model evaluation creation request."""
    pass


class ModelEvaluationResponse(ModelEvaluationBase):
    """Model evaluation response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    evaluated_by: UUID
    created_at: datetime


class TrainingRunBase(BaseModel):
    """Base training run schema."""
    model_version_id: UUID
    status: str = "pending"
    current_epoch: int = 0
    total_epochs: int = 3
    train_loss: Optional[Decimal] = None
    val_loss: Optional[Decimal] = None
    train_metrics: Dict[str, Decimal] = Field(default_factory=dict)
    val_metrics: Dict[str, Decimal] = Field(default_factory=dict)
    logs: List[str] = Field(default_factory=list)
    error: Optional[str] = None


class TrainingRunCreate(TrainingRunBase):
    """Training run creation request."""
    pass


class TrainingRunResponse(TrainingRunBase):
    """Training run response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class InferenceRequest(BaseModel):
    """Inference request."""
    model_version_id: UUID
    input_text: str
    task: ModelTask
    parameters: Dict[str, Any] = Field(default_factory=dict)


class InferenceResponse(BaseModel):
    """Inference response."""
    output: Any
    latency_ms: int
    tokens_used: Optional[int] = None
    confidence: Optional[Decimal] = None


class DatasetVersionBase(BaseModel):
    """Base dataset version schema."""
    name: str = Field(..., min_length=1, max_length=255)
    version: str
    description: Optional[str] = None
    task: ModelTask
    total_samples: int = 0
    train_samples: int = 0
    val_samples: int = 0
    test_samples: int = 0
    schema: Dict[str, Any] = Field(default_factory=dict)
    source: str = "synthetic"
    is_validated: bool = False


class DatasetVersionCreate(DatasetVersionBase):
    """Dataset version creation request."""
    pass


class DatasetVersionResponse(DatasetVersionBase):
    """Dataset version response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    created_by: UUID
    file_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime