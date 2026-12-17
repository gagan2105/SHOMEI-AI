"""SHOMEI AI - Training Dataset Format Specification"""

from typing import Dict, List, Any, Optional
from uuid import UUID
from decimal import Decimal
from datetime import datetime
import json


class DatasetVersion(BaseModel):
    """Versioned dataset for SLM fine-tuning."""
    id: UUID
    version: str
    name: str
    description: str
    task: str  # document_classification, field_extraction, mismatch_classification, etc.
    total_samples: int
    train_samples: int
    val_samples: int
    test_samples: int
    schema: Dict[str, Any]
    source: str = "synthetic"  # synthetic, real_anonymized, mixed
    is_validated: bool = False
    created_at: datetime
    created_by: UUID
    file_path: Optional[str] = None


class Sample(BaseModel):
    """A single training sample."""
    id: UUID
    input: str  # Raw text or extracted fields
    output: Dict[str, Any]  # Expected structured output (JSON)
    ground_truth: Optional[Dict[str, Any]] = None  # For evaluation
    metadata: Dict[str, Any] = {}
    scenario_category: Optional[str] = None  # e.g., "amount_mismatch", "missing_po", etc.
    source_document_id: Optional[UUID] = None
    annotation_timestamp: Optional[datetime] = None
    annotated_by: Optional[UUID] = None


class DatasetSplit(BaseModel):
    """A split of the dataset (train/val/test)."""
    name: str  # "train", "val", "test"
    samples: List[Sample]
    statistics: Dict[str, Any] = {}
    leakage_warning: bool = False  # Set if train/test leakage detected


class DatasetFormat(BaseModel):
    """The overall dataset format version."""
    version: str = "1.0.0"
    description: str = "SHOMEI AI SLM Fine-Tuning Dataset Format"
    schema_version: str = "1.0"
    samples: List[Sample]
    splits: Dict[str, DatasetSplit] = {
        "train": DatasetSplit(name="train", samples=[]),
        "val": DatasetSplit(name="val", samples=[]),
        "test": DatasetSplit(name="test", samples=[]),
    }
    business_vendor_splits: bool = True  # True = split by business/vendor to prevent leakage


class AnnotationGuidelines(BaseModel):
    """Guidelines for annotating training data."""
    input_format: str = "Raw text extracted from financial documents via OCR/SLM"
    output_format: str = "JSON with structured financial fields"
    required_fields_by_task: Dict[str, List[str]] = {
        "invoice_field_extraction": ["invoice_number", "amount", "date", "vendor"],
        "po_matching": ["po_number", "invoice_number", "amount", "vendor", "date"],
        "mismatch_classification": ["mismatch_type", "amount_difference", "root_cause"],
        "root_cause_prediction": ["cause_category", "confidence", "supporting_evidence"],
    }
    annotation_warnings: List[str] = []
    leakage_prevention: str = (
        "Split dataset by business entity or vendor, NOT randomly. "
        "Ensure no documents from the same vendor/business appear in both "
        "train and test splits."
    )


# Example sample templates
EXAMPLE_TEMPLATES = {
    "invoice_field_extraction": {
        "input": """INVOICE

Invoice Number: INV-2024-045
Date: 2024-03-15
Vendor: ABC Traders Pvt Ltd
Amount: ₹1,50,000.00
Tax: ₹18,000.00
Total: ₹1,68,000.00

Line Items:
1. Product A - 50 units @ ₹2,000.00/unit
2. Product B - 25 units @ ₹3,500.00/unit""",

        "output": json.dumps({
            "invoice_number": "INV-2024-045",
            "date": "2024-03-15",
            "vendor": "ABC Traders Pvt Ltd",
            "amount": "₹1,50,000.00",
            "tax_amount": "₹18,000.00",
            "total_amount": "₹1,68,000.00",
            "currency": "INR",
        }),
    },
    "po_matching": {
        "input": """PURCHASE ORDER

PO Number: PO-2024-112
Date: 2024-03-10
Vendor: ABC Traders Pvt Ltd
Amount: ₹1,50,000.00
Quantity: 100 units
Description: Product A and Product B

Terms: Net 30""",

        "output": json.dumps({
            "po_number": "PO-2024-112",
            "date": "2024-03-10",
            "vendor": "ABC Traders Pvt Ltd",
            "amount": "₹1,50,000.00",
            "quantity": 100,
            "currency": "INR",
        }),
    },
}


def init_empty_dataset() -> DatasetFormat:
    """Initialize an empty dataset format."""
    return DatasetFormat(
        samples=[],
        splits={
            "train": DatasetSplit(name="train", samples=[]),
            "val": DatasetSplit(name="val", samples=[]),
            "test": DatasetSplit(name="test", samples=[]),
        },
    )


def create_sample_from_extraction(
    document_id: UUID,
    raw_text: str,
    expected_output: Dict[str, Any],
    scenario_category: str,
) -> Sample:
    """Create a training sample from a document extraction."""
    from uuid import uuid4
    from datetime import datetime

    return Sample(
        id=uuid4(),
        input=raw_text,
        output=expected_output,
        ground_truth=expected_output,
        metadata={
            "source_document_id": str(document_id),
            "extraction_method": "ocr_slm",
        },
        scenario_category=scenario_category,
        source_document_id=document_id,
        annotated_by=None,
        annotated_at=None,  # Would be set during annotation
    )