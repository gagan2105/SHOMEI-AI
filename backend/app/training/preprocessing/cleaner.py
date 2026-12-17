"""SHOMEI AI - Training Data Cleaner"""

import re
import json
from typing import Any, Dict, List, Optional
from decimal import Decimal
from datetime import datetime


def clean_ocr_text(text: str) -> str:
    """Clean and normalize OCR-extracted text."""
    if not text:
        return ""

    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)

    # Normalize currency symbols and format
    text = text.replace('₹', '₹')  # Indian Rupee
    text = text.replace(' ', ' ')  # Non-breaking space

    # Fix common OCR errors in numbers
    # e.g., "1,00,000" → standardize
    text = re.sub(r'[\₹$€£]\s*([\d,]+)', r'⟦currency⟩\1', text)

    # Remove page headers/footers patterns (common in invoices)
    text = re.sub(r'Page\s+\d+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'Confidential', '', text, flags=re.IGNORECASE)

    # Normalize dashes/hyphens
    text = text.replace('--', '-')

    return text.strip()


def normalize_financial_value(value: Any) -> Optional[Decimal]:
    """Normalize a financial value string to Decimal."""
    if value is None or value == '':
        return None

    if isinstance(value, Decimal):
        return value

    # Remove currency symbols and whitespace
    value_str = str(value).strip()
    value_str = re.sub(r'[₹$€£,]', '', value_str)

    # Handle lakh/crore Indian numbering
    indian_match = re.search(r'([\d]+)\s*[Ll]akh', value_str, re.IGNORECASE)
    crore_match = re.search(r'([\d]+)\s*[Crr]ore', value_str, re.IGNORECASE)

    multiplier = 1
    if indian_match:
        try:
            multiplier = Decimal(indian_match.group(1)) * Decimal('100000')
            value_str = re.sub(r'\s*[Ll]akh', '', value_str, flags=re.IGNORECASE)
        except Exception:
            pass
    elif crore_match:
        try:
            multiplier = Decimal(crore_match.group(1)) * Decimal('10000000')
            value_str = re.sub(r'\s*[Crr]ore', '', value_str, flags=re.IGNORECASE)
        except Exception:
            pass

    try:
        parsed = Decimal(value_str)
        return parsed * multiplier
    except (InvalidOperation, ValueError):
        return None


def validate_sample_output(
    output: Dict[str, Any],
    expected_fields: List[str],
    task_type: str,
) -> Dict[str, Any]:
    """Validate that a sample output contains expected fields."""
    issues: List[str] = []
    warnings: List[str] = []
    missing: List[str] = []

    for field in expected_fields:
        if field not in output:
            missing.append(field)
            issues.append(f"Missing required field: {field}")

    # Task-specific validation
    if task_type == "invoice_field_extraction":
        # Amount should be a valid number string
        if "amount" in output:
            amount = output["amount"]
            if not re.match(r'^[\₹$€£]?\s*\d[\d,]*(?:\.\d{1,2})?$', str(amount)):
                warnings.append(f"Amount format may be invalid: {amount}")

    elif task_type == "mismatch_classification":
        # Should have mismatch_type
        if "mismatch_type" not in output:
            issues.append("Missing mismatch_type field")
        # Amount difference should be numeric
        if "amount_difference" in output:
            try:
                float(output["amount_difference"])
            except (ValueError, TypeError):
                warnings.append(f"amount_difference not a valid number")

    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "missing_fields": missing,
    }


def check_train_test_leakage(
    train_samples: List[Dict[str, Any]],
    test_samples: List[Dict[str, Any]],
    split_by: str = "vendor",
) -> Dict[str, Any]:
    """Check for train/test leakage by comparing vendors/businesses.

    Returns leakage report.
    """
    train_vendors = set()
    test_vendors = set()

    for sample in train_samples:
        metadata = sample.get("metadata", {})
        vendor = metadata.get("source_document_id", "")
        if vendor:
            train_vendors.add(str(vendor)[:8])  # First 8 chars as vendor ID

    for sample in test_samples:
        metadata = sample.get("metadata", {})
        vendor = metadata.get("source_document_id", "")
        if vendor:
            test_vendors.add(str(vendor)[:8])

    overlap = train_vendors & test_vendors

    leakage_percentage = (len(overlap) / max(len(test_vendors), 1)) * 100

    return {
        "leakage_detected": len(overlap) > 0,
        "train_vendors": len(train_vendors),
        "test_vendors": len(test_vendors),
        "overlapping_vendors": len(overlap),
        "leakage_percentage": round(leakage_percentage, 2),
        "recommendation": (
            "Split by vendor/business to prevent data leakage" if leakage_percentage > 0
            else "No significant leakage detected"
        ),
    }