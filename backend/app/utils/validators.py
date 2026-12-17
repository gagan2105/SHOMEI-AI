"""SHOMEI AI - Financial Validators"""

from decimal import Decimal, InvalidOperation
from typing import Any, Dict, List, Optional, Union
import re


def safe_decimal(value: Any) -> Optional[Decimal]:
    """Safely convert a value to Decimal."""
    if value is None:
        return None
    if isinstance(value, Decimal):
        return value
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None


def validate_amount(
    value: Any,
    min_value: Optional[Decimal] = None,
    max_value: Optional[Decimal] = None,
    allow_negative: bool = False,
) -> Dict[str, Any]:
    """Validate a financial amount."""
    amount = safe_decimal(value)
    errors: List[str] = []
    warnings: List[str] = []

    if amount is None:
        errors.append("Invalid amount format")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": None}

    if not allow_negative and amount < 0:
        errors.append("Amount cannot be negative")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": amount}

    if min_value is not None and amount < min_value:
        errors.append(f"Amount must be at least {min_value}")

    if max_value is not None and amount > max_value:
        errors.append(f"Amount must not exceed {max_value}")

    if amount == Decimal("0"):
        warnings.append("Amount is zero")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "value": amount,
    }


def validate_percentage(value: Any) -> Dict[str, Any]:
    """Validate a percentage value."""
    pct = safe_decimal(value)
    errors: List[str] = []
    warnings: List[str] = []

    if pct is None:
        errors.append("Invalid percentage format")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": None}

    if pct < 0 or pct > 100:
        errors.append("Percentage must be between 0 and 100")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": pct}

    if pct == 0:
        warnings.append("Percentage is zero")

    if pct == 100:
        warnings.append("Percentage is 100%")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "value": pct,
    }


def validate_date_format(date_str: Any, format: str = "YYYY-MM-DD") -> Dict[str, Any]:
    """Validate a date string format."""
    import datetime

    errors: List[str] = []
    warnings: List[str] = []

    if not date_str:
        errors.append("Date is required")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": None}

    try:
        # Try common formats
        parsed = None
        for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%m-%d-%Y"]:
            try:
                parsed = datetime.datetime.strptime(str(date_str), fmt)
                break
            except ValueError:
                continue

        if parsed is None:
            errors.append(f"Date must be in format {format}")
            return {"valid": False, "errors": errors, "warnings": warnings, "value": None}

        return {
            "valid": True,
            "errors": errors,
            "warnings": warnings,
            "value": parsed.strftime("%Y-%m-%d"),
        }

    except Exception as e:
        errors.append(f"Date validation error: {str(e)}")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": None}


def validate_vendor_name(vendor: Any) -> Dict[str, Any]:
    """Validate a vendor name."""
    errors: List[str] = []
    warnings: List[str] = []

    if not vendor:
        errors.append("Vendor name is required")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": None}

    vendor_str = str(vendor).strip()
    if len(vendor_str) < 2:
        errors.append("Vendor name must be at least 2 characters")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": vendor_str}

    if len(vendor_str) > 100:
        errors.append("Vendor name must not exceed 100 characters")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": vendor_str}

    # Check for valid characters
    if not re.match(r'^[\p{L}\p{N}\s\-\'.,]+$', vendor_str, re.UNICODE):
        errors.append("Vendor name contains invalid characters")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": vendor_str}

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "value": vendor_str,
    }


def validate_document_hash(hash_value: Any) -> Dict[str, Any]:
    """Validate a SHA-256 document hash."""
    errors: List[str] = []
    warnings: List[str] = []

    if not hash_value:
        errors.append("Document hash is required")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": None}

    hash_str = str(hash_value).strip()

    # SHA-256 should be 64 hex characters
    if not re.match(r'^[a-fA-F0-9]{64}$', hash_str):
        errors.append("Invalid SHA-256 hash format (should be 64 hex characters)")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": hash_str}

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "value": hash_str,
    }


def validate_field_confidence(confidence: Any) -> Dict[str, Any]:
    """Validate a confidence score (0-1)."""
    errors: List[str] = []
    warnings: List[str] = []

    try:
        conf = float(confidence)
    except (TypeError, ValueError):
        errors.append("Confidence must be a numeric value")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": None}

    if conf < 0 or conf > 1:
        errors.append("Confidence must be between 0 and 1")
        return {"valid": False, "errors": errors, "warnings": warnings, "value": None}

    if conf == 0:
        warnings.append("Confidence is 0 - verify extraction")

    if conf == 1:
        warnings.append("Confidence is 1 - verify no hallucination")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "value": Decimal(str(confidence)),
    }


def validate_financial_fields(
    extracted_fields: Dict[str, Any],
    document_type: str,
) -> Dict[str, Any]:
    """Validate extracted financial fields using deterministic rules.

    Returns dict with:
    - status: "valid", "pending", or "failed"
    - error: Error message if validation failed
    - confidence: Overall confidence score (0-1)
    - checks_performed: List of checks performed
    """
    import json

    checks_performed: List[str] = []
    errors: List[str] = []
    warnings: List[str] = []
    overall_confidence = 0.0

    # Required fields by document type
    required_fields = {
        "invoice": ["amount", "date", "vendor"],
        "purchase_order": ["po_number", "amount", "date", "vendor"],
        "goods_receipt": ["grn_number", "quantity_received", "date", "vendor"],
    }

    # Check for required fields
    fields_needed = required_fields.get(document_type, [])
    found_required = [f for f in fields_needed if f in extracted_fields]

    checks_performed.append(f"Required field check: {len(found_required)}/{len(fields_needed)} fields found")

    if len(found_required) < len(fields_needed):
        missing = set(fields_needed) - set(found_required)
        warnings.append(f"Missing required fields: {', '.join(missing)}")

    # Validate amounts
    if "amount" in extracted_fields:
        amount_result = validate_amount(extracted_fields["amount"])
        checks_performed.append("Amount validation performed")
        if not amount_result["valid"]:
            errors.extend(amount_result["errors"])
        overall_confidence += amount_result["value"] * 0.3 if amount_result["value"] else 0

    # Validate dates
    if "date" in extracted_fields:
        date_result = validate_date_format(extracted_fields["date"])
        checks_performed.append("Date format validation performed")
        if not date_result["valid"]:
            errors.extend(date_result["errors"])
        overall_confidence += 0.2 if date_result["valid"] else 0

    # Validate vendor names
    if "vendor" in extracted_fields:
        vendor_result = validate_vendor_name(extracted_fields["vendor"])
        checks_performed.append("Vendor name validation performed")
        if not vendor_result["valid"]:
            errors.extend(vendor_result["errors"])
        overall_confidence += 0.1 if vendor_result["valid"] else 0

    # Calculate overall confidence
    if checks_performed:
        overall_confidence = min(round(overall_confidence / len(checks_performed), 2), 1.0)
    else:
        overall_confidence = 0.5

    # Determine status
    if errors:
        status = "failed"
    elif not found_required and document_type in required_fields:
        status = "pending"
    else:
        status = "valid"

    return {
        "status": status,
        "error": "; ".join(errors) if errors else None,
        "confidence": overall_confidence,
        "checks_performed": checks_performed,
        "warnings": warnings,
    }