"""SHOMEI AI - Document Understanding Agent"""

from enum import Enum
from typing import Dict, Any, Optional, List
from uuid import UUID
from decimal import Decimal

from langgraph.graph import StateGraph, END
from pydantic import BaseModel


class ExtractionField(str, Enum):
    """Structured financial fields."""
    INVOICE_NUMBER = "invoice_number"
    AMOUNT = "amount"
    DATE = "date"
    VENDOR = "vendor"
    PO_NUMBER = "po_number"
    QUANTITY = "quantity"
    CURRENCY = "currency"
    TAX_AMOUNT = "tax_amount"
    LINE_ITEMS = "line_items"


class EvidenceRef(BaseModel):
    """Reference to supporting evidence."""
    claim_id: UUID
    source_document: UUID
    relationship: str  # supports, contradicts


class DocumentUnderstandingState(BaseModel):
    """State for the document understanding agent."""
    document_id: UUID
    original_text: str
    ocr_text: str
    extracted_fields: Dict[str, ExtractionField] = {}
    field_confidence: Dict[str, float] = {}
    normalized_structure: Dict[str, Any] = {}
    source_references: List[EvidenceRef] = []
    missing_fields: List[str] = []
    processing_notes: List[str] = []


class DocumentUnderstandingAgent:
    """Document Understanding Agent - extracts financial information,
    normalizes document structures, attaches source references,
    and identifies missing fields."""

    def __init__(self):
        self.workflow = self._build_workflow()

    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for document understanding."""
        workflow = StateGraph(DocumentUnderstandingState)

        # Add nodes
        workflow.add_node("extract_basic", self._extract_basic_fields)
        workflow.add_node("normalize_structure", self._normalize_structure)
        workflow.add_node("attach_references", self._attach_source_references)
        workflow.add_node("identify_gaps", self._identify_missing_fields)

        # Set entry point
        workflow.set_entry_point("extract_basic")

        # Add edges
        workflow.add_edge("extract_basic", "normalize_structure")
        workflow.add_edge("normalize_structure", "attach_references")
        workflow.add_edge("attach_references", "identify_gaps")
        workflow.add_edge("identify_gaps", END)

        return workflow

    async def _extract_basic_fields(self, state: DocumentUnderstandingState) -> DocumentUnderstandingState:
        """Extract basic financial fields from OCR text."""
        import re
        from decimal import Decimal

        text = state.ocr_text
        fields = state.extracted_fields
        confidence = state.field_confidence

        # Extract amount
        amount_match = re.search(r'[\₹$€£]\s*[\d,]+\.?\d*', text)
        if amount_match:
            try:
                amount_str = amount_match.group(0)
                amount_val = Decimal(amount_str.replace("₹", "").replace("$", "").replace("€", "").replace("£", "").strip())
                fields[ExtractionField.AMOUNT] = amount_val
                confidence[ExtractionField.AMOUNT] = 0.85
            except Exception:
                pass

        # Extract date
        date_match = re.search(r'\d{1,2}[/\-\s]\d{1,2}[/\-\s]\d{2,4}', text)
        if date_match:
            fields[ExtractionField.DATE] = date_match.group()
            confidence[ExtractionField.DATE] = 0.75

        # Extract vendor
        vendor_match = re.search(r'(?:from|vendor|seller)[:\s]+([A-Za-z0-9\s\-]+?)(?:\n|$)', text, re.IGNORECASE)
        if vendor_match:
            fields[ExtractionField.VENDOR] = vendor_match.group(1).strip()[:100]
            confidence[ExtractionField.VENDOR] = 0.7

        # Extract invoice number
        po_match = re.search(r'invoice[:\s]+#?\s*([A-Za-z0-9\-/]+)', text, re.IGNORECASE)
        if po_match:
            fields[ExtractionField.INVOICE_NUMBER] = po_match.group(1)
            confidence[ExtractionField.INVOICE_NUMBER] = 0.8

        state.extracted_fields = fields
        state.field_confidence = confidence

        return state

    async def _normalize_structure(self, state: DocumentUnderstandingState) -> DocumentUnderstandingState:
        """Normalize the extracted structure to a canonical format."""
        fields = state.extracted_fields
        normalized = {}

        # Normalize all extracted fields to standard keys
        field_mapping = {
            ExtractionField.AMOUNT: "amount",
            ExtractionField.DATE: "date",
            ExtractionField.VENDOR: "vendor",
            ExtractionField.INVOICE_NUMBER: "invoice_number",
            ExtractionField.PO_NUMBER: "po_number",
        }

        for field, key in field_mapping.items():
            if field in fields:
                normalized[key] = {
                    "value": str(fields[field]),
                    "confidence": state.field_confidence.get(field, 0.5),
                    "source": "ocr_slm",
                }

        state.normalized_structure = normalized
        return state

    async def _attach_source_references(self, state: DocumentUnderstandingState) -> DocumentUnderstandingState:
        """Attach source references to extracted fields."""
        # In production, this would link to specific OCR bounding boxes,
        # page numbers, and original document positions
        fields = state.extracted_fields
        references = []

        for field_name in fields:
            references.append(EvidenceRef(
                claim_id=UUID(int=0),  # Placeholder
                source_document=UUID(int=0),
                relationship="extracted_from",
            ))

        state.source_references = references
        return state

    async def _identify_missing_fields(self, state: DocumentUnderstandingState) -> DocumentUnderstandingState:
        """Identify missing fields based on document type expectations."""
        fields = state.extracted_fields
        missing = []

        # Expected fields by type
        expected = {
            "invoice": [ExtractionField.AMOUNT, ExtractionField.DATE, ExtractionField.VENDOR,
                       ExtractionField.INVOICE_NUMBER],
            "purchase_order": [ExtractionField.PO_NUMBER, ExtractionField.AMOUNT,
                              ExtractionField.DATE, ExtractionField.VENDOR],
        }

        doc_type = "invoice"  # Would come from triage agent

        for exp_field in expected.get(doc_type, []):
            if exp_field not in fields:
                field_names = {
                    ExtractionField.AMOUNT: "amount",
                    ExtractionField.DATE: "date",
                    ExtractionField.VENDOR: "vendor",
                    ExtractionField.INVOICE_NUMBER: "invoice number",
                    ExtractionField.PO_NUMBER: "PO number",
                }
                missing.append(field_names.get(exp_field, exp_field))

        state.missing_fields = missing
        return state

    async def understand(self, document_id: UUID, original_text: str, ocr_text: str) -> DocumentUnderstandingState:
        """Run the full document understanding workflow."""
        initial_state = DocumentUnderstandingState(
            document_id=document_id,
            original_text=original_text,
            ocr_text=ocr_text,
        )

        result = await self.workflow.ainvoke(initial_state)
        return result


# Export agent instance
document_understanding_agent = DocumentUnderstandingAgent()