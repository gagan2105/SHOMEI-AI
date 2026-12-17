"""SHOMEI AI - Reconciliation Matcher"""

from decimal import Decimal, InvalidOperation
from typing import Dict, Any, List, Optional, Tuple
import re

from app.utils.validators import validate_amount, validate_date_format, validate_vendor_name


class ReconciliationMatcher:
    """Core reconciliation matching logic for financial documents."""

    # Matching thresholds
    AMOUNT_TOLERANCE_PERCENT = Decimal("5.0")  # 5% tolerance
    AMOUNT_TOLABSOLUTE = Decimal("1.0")  # $1 absolute tolerance
    CONFIDENCE_HIGH = Decimal("90")  # 90%
    CONFIDENCE_MEDIUM = Decimal("70")  # 70%
    CONFIDENCE_LOW = Decimal("50")  # 50%

    @staticmethod
    def compare_amounts(
        expected: Any,
        actual: Any,
        tolerance_percent: Optional[Decimal] = None,
        tolerance_absolute: Optional[Decimal] = None,
    ) -> Dict[str, Any]:
        """Compare two amounts and return match details.

        Returns dict with:
        - matched: Whether amounts match within tolerance
        - expected: Expected amount as Decimal
        - actual: Actual amount as Decimal
        - difference: Absolute difference
        - percentage_difference: Percentage difference
        - tolerance_used: Tolerance applied
        - severity: Match severity (none, low, medium, high, critical)
        """
        exp = validate_amount(expected).get("value")
        act = validate_amount(actual).get("value")

        if exp is None or act is None:
            return {
                "matched": False,
                "expected": None,
                "actual": None,
                "difference": None,
                "percentage_difference": None,
                "tolerance_used": None,
                "severity": "critical",
                "errors": ["Invalid amount format"],
            }

        # Calculate difference
        try:
            diff = abs(exp - act)
        except Exception:
            return {
                "matched": False,
                "expected": exp,
                "actual": act,
                "difference": None,
                "percentage_difference": None,
                "tolerance_used": None,
                "severity": "critical",
                "errors": ["Error calculating difference"],
            }

        # Calculate percentage difference
        if exp != 0:
            pct_diff = (diff / abs(exp)) * Decimal("100")
        else:
            pct_diff = Decimal("0") if act == 0 else Decimal("100")

        # Use defaults if not specified
        tol_pct = tolerance_percent or Decimal(str(ReconciliationMatcher.AMOUNT_TOLERANCE_PERCENT))
        tol_abs = tolerance_absolute or Decimal(str(ReconciliationMatcher.AMOUNT_TOLABSOLUTE))

        # Determine match
        matched = diff <= tol_abs or pct_diff <= tol_pct

        # Determine severity
        if matched:
            severity = "none"
            if pct_diff > tol_pct / Decimal("2"):
                severity = "low"
            if pct_diff > tol_pct:
                severity = "medium"
        else:
            severity = "critical" if pct_diff > Decimal("20") else "high"

        return {
            "matched": matched,
            "expected": exp,
            "actual": act,
            "difference": diff,
            "percentage_difference": round(pct_diff, 2),
            "tolerance_used": {"percent": tol_pct, "absolute": tol_abs},
            "severity": severity,
            "errors": [],
        }

    @staticmethod
    def compare_vendors(
        vendor1: Any,
        vendor2: Any,
    ) -> Dict[str, Any]:
        """Compare two vendor names.

        Returns dict with:
        - matched: Whether vendors match
        - vendor1: First vendor name
        - vendor2: Second vendor name
        - similarity: Similarity score (0-100)
        - errors: List of validation errors
        """
        v1 = validate_vendor_name(vendor1).get("value", "")
        v2 = validate_vendor_name(vendor2).get("value", "")

        # Exact match
        exact_match = v1.lower().strip() == v2.lower().strip()

        # Simple similarity: character-level
        if exact_match:
            similarity = 100
        elif not v1 or not v2:
            similarity = 0
        else:
            # Count matching characters
            v1_clean = re.sub(r'[^\w\s]', '', v1.lower())
            v2_clean = re.sub(r'[^\w\s]', '', v2.lower())

            if not v1_clean and not v2_clean:
                similarity = 100
            elif not v1_clean or not v2_clean:
                similarity = 0
            else:
                # Simple Jaccard-like similarity
                set1 = set(v1_clean.split())
                set2 = set(v2_clean.split())
                intersection = len(set1 & set2)
                union = len(set1 | set2)
                similarity = round((intersection / union * 100) if union > 0 else 0, 2)

        return {
            "matched": exact_match,
            "vendor1": v1,
            "vendor2": v2,
            "similarity": similarity,
            "errors": [],
        }

    @staticmethod
    def compare_dates(
        date1: Any,
        date2: Any,
        tolerance_days: int = 30,
    ) -> Dict[str, Any]:
        """Compare two dates.

        Returns dict with:
        - matched: Whether dates match within tolerance
        - date1: First date
        - date2: Second date
        - difference_days: Difference in days
        - tolerance_days: Tolerance applied
        - errors: List of validation errors
        """
        d1 = validate_date_format(date1).get("value")
        d2 = validate_date_format(date2).get("value")

        if not d1 or not d2:
            return {
                "matched": False,
                "date1": None,
                "date2": None,
                "difference_days": None,
                "tolerance_days": tolerance_days,
                "errors": ["Invalid date format"],
            }

        try:
            from datetime import datetime
            dt1 = datetime.strptime(d1, "%Y-%m-%d")
            dt2 = datetime.strptime(d2, "%Y-%m-%d")
        except ValueError:
            return {
                "matched": False,
                "date1": d1,
                "date2": d2,
                "difference_days": None,
                "tolerance_days": tolerance_days,
                "errors": ["Could not parse dates"],
            }

        delta = abs((dt2 - dt1).days)

        matched = delta <= tolerance_days

        return {
            "matched": matched,
            "date1": d1,
            "date2": d2,
            "difference_days": delta,
            "tolerance_days": tolerance_days,
            "errors": [],
        }

    @staticmethod
    def determine_reconciliation_status(
        amount_match: Dict[str, Any],
        vendor_match: Dict[str, Any],
        date_match: Dict[str, Any],
        mismatch_types: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Determine the overall reconciliation status based on multiple criteria.

        Returns dict with:
        - status: ReconciliationStatus enum value
        - match_score: Score 0-100
        - reason: Human-readable reason
        - requires_investigation: Whether investigation is needed
        - severity: Severity level
        """
        mismatch_types = mismatch_types or []
        errors: List[str] = []
        warnings: List[str] = []

        # Check all matches
        amount_ok = amount_match.get("matched", False)
        vendor_ok = vendor_match.get("matched", True)  # Vendor match is optional in some cases
        date_ok = date_match.get("matched", False)

        # Count mismatches
        critical_issues = 0
        if not amount_ok:
            critical_issues += 1
        if not date_ok:
            critical_issues += 1

        # Determine status
        match_score = 100
        if not amount_ok:
            match_score -= 40
        if not vendor_ok:
            match_score -= 20
        if not date_ok:
            match_score -= 20

        # Clamp to 0-100
        match_score = max(0, min(100, match_score))

        # Determine status
        if critical_issues >= 2:
            status = "mismatch"
            requires_investigation = True
            severity = "high"
        elif critical_issues == 1:
            status = "partial_match"
            requires_investigation = True
            severity = "medium"
        elif not amount_ok:
            status = "mismatch"
            requires_investigation = False
            severity = "medium"
        elif not vendor_ok:
            status = "partial_match"
            requires_investigation = False
            severity = "low"
        elif not date_ok:
            status = "partial_match"
            requires_investigation = True
            severity = "low"
        else:
            status = "matched"
            requires_investigation = False
            severity = "none"

        # Add warnings
        if not vendor_ok:
            warnings.append("Vendor names differ - verify they refer to same entity")
        if not date_ok and abs(date_match.get("difference_days", 0)) > 90:
            warnings.append("Date difference exceeds 90 days - verify timing")

        # Reason
        reasons = []
        if not amount_ok:
            reasons.append(f"Amount mismatch: {amount_match.get('difference', 0)} difference")
        if not vendor_ok:
            reasons.append(f"Vendor name difference: similarity {vendor_match.get('similarity', 0)}%")
        if not date_ok:
            reasons.append(f"Date difference: {date_match.get('difference_days', 0)} days")
        if not reasons:
            reasons.append("All fields match within tolerance")

        reason = ". ".join(reasons)

        return {
            "status": status,
            "match_score": match_score,
            "reason": reason,
            "requires_investigation": requires_investigation,
            "severity": severity,
            "errors": errors,
            "warnings": warnings,
        }


# Export matcher instance
matcher = ReconciliationMatcher()


def reconcile_invoices(
    po_data: Dict[str, Any],
    invoice_data: Dict[str, Any],
    grn_data: Optional[Dict[str, Any]] = None,
    bank_data: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Perform full invoice reconciliation across multiple documents.

    Returns comprehensive reconciliation result.
    """
    results = []

    # 1. Compare PO and Invoice amounts
    po_amount = po_data.get("amount", 0)
    invoice_amount = invoice_data.get("amount", 0)
    amount_comparison = matcher.compare_amounts(po_amount, invoice_amount)
    results.append({
        "comparison": "po_to_invoice_amount",
        "expected": po_amount,
        "actual": invoice_amount,
        "result": amount_comparison,
    })

    # 2. Compare vendors
    po_vendor = po_data.get("vendor", "")
    invoice_vendor = invoice_data.get("vendor", "")
    vendor_comparison = matcher.compare_vendors(po_vendor, invoice_vendor)
    results.append({
        "comparison": "po_to_invoice_vendor",
        "expected": po_vendor,
        "actual": invoice_vendor,
        "result": vendor_comparison,
    })

    # 3. Compare dates if available
    po_date = po_data.get("date", "")
    invoice_date = invoice_data.get("date", "")
    date_comparison = matcher.compare_dates(po_date, invoice_date)
    results.append({
        "comparison": "po_to_invoice_date",
        "expected": po_date,
        "actual": invoice_date,
        "result": date_comparison,
    })

    # 4. If GRN available, compare with invoice
    if grn_data:
        grn_amount = grn_data.get("amount", 0) or grn_data.get("total_amount", 0)
        invoice_amt = invoice_data.get("amount", 0)
        grn_amount_comparison = matcher.compare_amounts(grn_amount, invoice_amt)
        results.append({
            "comparison": "invoice_to_grn_amount",
            "expected": grn_amount,
            "actual": invoice_amt,
            "result": grn_amount_comparison,
        })

        grn_vendor = grn_data.get("vendor", "")
        grn_vendor_comparison = matcher.compare_vendors(invoice_vendor, grn_vendor)
        results.append({
            "comparison": "invoice_to_grn_vendor",
            "expected": grn_vendor,
            "actual": grn_vendor,
            "result": grn_vendor_comparison,
        })

    # 5. If bank payment available, compare with invoice
    if bank_data:
        bank_amount = bank_data.get("amount", 0)
        invoice_amt = invoice_data.get("amount", 0)
        bank_amount_comparison = matcher.compare_amounts(bank_amount, invoice_amt)
        results.append({
            "comparison": "invoice_to_bank_amount",
            "expected": bank_amount,
            "actual": invoice_amt,
            "result": bank_amount_comparison,
        })

        bank_vendor = bank_data.get("vendor", "")
        bank_vendor_comparison = matcher.compare_vendors(invoice_vendor, bank_vendor)
        results.append({
            "comparison": "invoice_to_bank_vendor",
            "expected": bank_vendor,
            "actual": bank_vendor,
            "result": bank_vendor_comparison,
        })

    # 6. Determine overall status
    all_results = [r["result"] for r in results]

    # Collect all mismatched fields
    mismatched_fields = []
    for r in all_results:
        if not r["result"].get("matched", False):
            mismatched_fields.append({
                "comparison": r["comparison"],
                "detail": r["result"].get("severity", "unknown"),
            })

    overall = matcher.determine_reconciliation_status(
        amount_match=amount_comparison,
        vendor_match=vendor_comparison,
        date_match=date_comparison,
        mismatch_types=[m["comparison"] for m in mismatched_fields],
    )

    # Add mismatched fields to overall
    overall["mismatched_fields"] = mismatched_fields

    return overall