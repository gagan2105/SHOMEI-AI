"""SHOMEI AI - Small Language Model Field Extractor"""

import json
import asyncio
from typing import Dict, Any, Optional, List
from decimal import Decimal

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from app.core.config import settings


class SLMFieldExtractor:
    """Small Language Model for extracting structured financial fields from text."""

    def __init__(self, model_name: str = None, device: str = "cpu"):
        self.model_name = model_name or settings.SLM_BASE_MODEL
        self.device = device
        self.genai = None

        if GEMINI_AVAILABLE and settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.genai = genai

    async def extract_fields(
        self,
        raw_text: str,
        document_type: Optional[str] = None,
        confidence_threshold: float = 0.5,
    ) -> Dict[str, Any]:
        """Extract structured financial fields from raw OCR text.

        Returns dict with:
        - extracted_fields: Dict of field_name -> value with confidence
        - raw_text: Original text
        - confidence: Overall confidence score
        - extraction_method: Method used (gemini_slm, paddleocr, etc.)
        - validation_errors: List of validation errors found
        """
        if self.genai:
            return await self._extract_with_gemini(
                raw_text, document_type, confidence_threshold
            )
        else:
            return self._extract_deterministic(
                raw_text, document_type, confidence_threshold
            )

    async def _extract_with_gemini(
        self,
        raw_text: str,
        document_type: Optional[str],
        confidence_threshold: float,
    ) -> Dict[str, Any]:
        """Extract fields using Google Gemini API."""

        # Determine the extraction prompt based on document type
        prompt = self._build_extraction_prompt(raw_text, document_type)

        try:
            model = self.genai.GenerativeModel('gemini-1.5-pro')
            response = await asyncio.to_thread(
                model.generate_content,
                prompt
            )

            if response and response.text:
                # Parse the JSON response
                try:
                    result = json.loads(response.text)
                    return self._post_process_gemini_result(result, confidence_threshold)
                except json.JSONDecodeError:
                    # Try to extract JSON from the response
                    return self._extract_json_from_response(response.text, confidence_threshold)
            else:
                return self._fallback_extraction(raw_text, document_type, confidence_threshold)

        except Exception as e:
            import traceback
            traceback.print_exc()
            return self._fallback_extraction(raw_text, document_type, confidence_threshold)

    def _build_extraction_prompt(self, raw_text: str, document_type: Optional[str]) -> str:
        """Build the SLM extraction prompt."""

        type_instruction = ""
        if document_type == "invoice":
            type_instruction = """
            This is an INVOICE document. Extract the following fields and return as JSON:
            - invoice_number: The invoice number
            - amount: The total amount (as string, preserve currency symbol)
            - date: The invoice date (YYYY-MM-DD format)
            - vendor: The vendor/supplier name
            - po_number: Purchase order number if mentioned
            - tax_amount: Tax amount if separately stated
            - currency: Currency code (INR, USD, etc.)
            - line_items: Array of line items with description, quantity, unit_price, amount

            Return ONLY valid JSON with these keys. Do not include any explanatory text.
            """
        elif document_type == "purchase_order":
            type_instruction = """
            This is a PURCHASE ORDER document. Extract the following fields and return as JSON:
            - po_number: The purchase order number
            - amount: The PO total amount
            - date: The PO date
            - vendor: The vendor name
            - quantity: Ordered quantity
            - description: Description of goods/services
            - currency: Currency code
            - terms: Payment terms if mentioned

            Return ONLY valid JSON. Do not include any explanatory text.
            """
        elif document_type == "goods_receipt":
            type_instruction = """
            This is a GOODS RECEIPT NOTE document. Extract the following fields and return as JSON:
            - grn_number: The GRN number
            - quantity_received: Quantity received
            - date: Receipt date
            - vendor: Vendor name
            - description: Description of goods received
            - po_number: Associated purchase order number

            Return ONLY valid JSON. Do not include any explanatory text.
            """
        else:
            type_instruction = """
            This is a FINANCIAL document. Extract all monetary amounts, dates, vendor names, and identifiers.
            Return as JSON with these keys where applicable:
            - amount: Any monetary amount found
            - date: Any date found
            - vendor: Vendor/company name
            - identifiers: Any invoice/PO/GRN numbers
            - raw_text: Summary of extracted information

            Return ONLY valid JSON. Do not include any explanatory text.
            """

        return f"""
        {type_instruction}

        RAW TEXT FROM DOCUMENT:
        {raw_text}

        Extracted JSON:
        """

    def _post_process_gemini_result(
        self, result: Dict[str, Any], confidence_threshold: float
    ) -> Dict[str, Any]:
        """Post-process Gemini extraction result."""

        # Ensure confidence is included
        if "confidence" not in result:
            # Calculate confidence based on field completeness
            filled_fields = sum(1 for v in result.values() if v and str(v).strip())
            total_fields = len([k for k in result.keys() if k != "confidence"])
            result["confidence"] = round(filled_fields / max(total_fields, 1), 2) if total_fields else 0

        # Ensure all values are strings (not numbers that lost formatting)
        for key, value in result.items():
            if key != "confidence" and value is not None:
                result[key] = str(value).strip()

        return result

    def _extract_json_from_response(
        self, response_text: str, confidence_threshold: float
    ) -> Dict[str, Any]:
        """Extract JSON from Gemini response that isn't pure JSON."""

        import re

        # Try to find JSON object in the response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            try:
                result = json.loads(json_match.group(0))
                return self._post_process_gemini_result(result, confidence_threshold)
            except json.JSONDecodeError:
                pass

        # Fall back to deterministic extraction
        return self._fallback_extraction("", None, confidence_threshold)

    def _fallback_extraction(
        self, raw_text: str, document_type: Optional[str], confidence_threshold: float
    ) -> Dict[str, Any]:
        """Fallback deterministic extraction when LLM is unavailable."""

        return self._extract_deterministic(raw_text, document_type, confidence_threshold)

    def _extract_deterministic(
        self,
        raw_text: str,
        document_type: Optional[str],
        confidence_threshold: float,
    ) -> Dict[str, Any]:
        """Deterministic field extraction using regex patterns."""

        import re

        extracted: Dict[str, Any] = {}
        confidence_scores: Dict[str, float] = {}

        # Common patterns for financial documents
        patterns = {
            "amount": [
                r'[\₹$€£]\s*[\d,]+\.?\d*',
                r'Amount[:\s]+[\₹$€£]\s*[\d,]+\.?\d*',
                r'Total[:\s]+[\₹$€£]\s*[\d,]+\.?\d*',
                r'Subtotal[:\s]+[\₹$€£]\s*[\d,]+\.?\d*',
            ],
            "date": [
                r'\d{1,2}[/\-\s]\d{1,2}[/\-\s]\d{2,4}',
                r'\d{4}[/\-\s]\d{1,2}[/\-\s]\d{1,2}',
            ],
            "vendor": [
                r'From[:\s]+([A-Za-z0-9\s\-]+?)(?:\n|$)',
                r'Vendor[:\s]+([A-Za-z0-9\s\-]+?)(?:\n|$)',
            ],
            "invoice_number": [
                r'Invoice[:\s]+([A-Za-z0-9\-/]+)',
                r'INV[:\s]+([A-Za-z0-9\-/]+)',
            ],
            "po_number": [
                r'PO[:\s]+#?\s*([A-Za-z0-9\-/]+)',
                r'Purchase.Order[:\s]+#?\s*([A-Za-z0-9\-/]+)',
            ],
        }

        for field_name, pattern_list in patterns.items():
            for pattern in pattern_list:
                match = re.search(pattern, raw_text, re.IGNORECASE)
                if match:
                    extracted[field_name] = match.group(1).strip() if len(match.groups()) > 0 else match.group(0).strip()
                    confidence_scores[field_name] = 0.7  # Base confidence for regex
                    break  # Use first matching pattern

        # If no fields extracted, add raw text summary
        if not extracted:
            extracted["raw_text"] = raw_text[:200] if raw_text else ""

        # Calculate overall confidence
        if confidence_scores:
            overall_confidence = sum(confidence_scores.values()) / len(confidence_scores)
        else:
            overall_confidence = 0.5

        # Apply threshold
        final_fields = {
            k: v for k, v in extracted.items()
            if k != "raw_text" or overall_confidence >= confidence_threshold
        }

        return {
            "extracted_fields": final_fields,
            "confidence": round(overall_confidence, 2),
            "extraction_method": "deterministic_regex",
            "validation_errors": [],
        }


# Export
extractor = SLMFieldExtractor()

def extract_financial_fields(
    raw_text: str,
    document_type: Optional[str] = None,
) -> Dict[str, Any]:
    """Convenience function to extract fields from text."""
    return asyncio.run(extractor.extract_fields(raw_text, document_type))