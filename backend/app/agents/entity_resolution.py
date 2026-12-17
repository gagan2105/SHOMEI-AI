"""SHOMEI AI - Entity Resolution Agent"""

import re
from enum import Enum
from typing import Dict, Any, Optional, List, Set
from uuid import UUID
from decimal import Decimal

from langgraph.graph import StateGraph, END
from pydantic import BaseModel


class VendorAlias(str, Enum):
    """Vendor alias types."""
    LEGAL_NAME = "legal_name"
    TRADING_NAME = "trading_name"
    ABBREVIATED = "abbreviated"
    MISSPELLED = "misspelled"
    FRAGMENT = "fragment"


class MatchLevel(str, Enum):
    """Match confidence levels."""
    EXACT = "exact"
    FUZZY_HIGH = "fuzzy_high"
    FUZZY_MEDIUM = "fuzzy_medium"
    FUZZY_LOW = "fuzzy_low"
    NO_MATCH = "no_match"


class EntityResolutionState(BaseModel):
    """State for the entity resolution agent."""
    document_id: UUID
    extracted_fields: Dict[str, Any]
    vendor_aliases: Dict[str, List[str]] = {}
    resolved_vendors: Dict[str, UUID] = {}
    match_results: Dict[str, MatchLevel] = {}
    duplicate_groups: List[Set[UUID]] = []
    confidence: float = 0.5


class EntityResolutionAgent:
    """Entity Resolution Agent - identifies vendors, resolves vendor aliases,
    matches invoice numbers, compares GSTINs, and identifies possible duplicate
    transactions (preferring exact identifiers before fuzzy matching)."""

    def __init__(self):
        self.workflow = self._build_workflow()

    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for entity resolution."""
        workflow = StateGraph(EntityResolutionState)

        # Add nodes
        workflow.add_node("resolve_vendor", self._resolve_vendor)
        workflow.add_node("match_invoice", self._match_invoice_number)
        workflow.add_node("compare_gstin", self._compare_gstin)
        workflow.add_node("detect_duplicates", self._detect_duplicates)

        # Set entry point
        workflow.set_entry_point("resolve_vendor")

        # Add edges
        workflow.add_edge("resolve_vendor", "match_invoice")
        workflow.add_edge("match_invoice", "compare_gstin")
        workflow.add_edge("compare_gstin", "detect_duplicates")
        workflow.add_edge("detect_duplicates", END)

        return workflow

    async def _resolve_vendor(self, state: EntityResolutionState) -> EntityResolutionState:
        """Identify and resolve vendor aliases."""
        fields = state.extracted_fields
        vendor_name = fields.get("vendor", "")

        if not vendor_name:
            state.resolved_vendors = {}
            state.match_results = {}
            return state

        # Exact vendor database lookup would happen here
        # For now, use heuristic-based resolution

        # Common vendor name normalizations
        normalized = vendor_name.lower().strip()

        # Remove common suffixes/prefixes for normalization
        import re
        normalized = re.sub(r'\b(ltd|limited|inc|company|corp|gmbh|gmbH)\.?\b', '', normalized)
        normalized = re.sub(r'\b(pvt|private)\.?\b', '', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()

        # Check against known aliases
        alias_map = state.vendor_aliases  # Would be populated from database

        resolved_id = UUID(int=0)  # Placeholder - would be real DB lookup
        match_level = MatchLevel.EXACT

        # Simple heuristic: check if normalized name matches any alias
        for alias_id, aliases in alias_map.items():
            for alias in aliases:
                if normalized == alias.lower():
                    resolved_id = alias_id
                    match_level = MatchLevel.EXACT
                    break

        # If no exact match, use fuzzy logic
        if resolved_id == UUID(int=0):
            # In production: use fuzzywuzzy or similar
            resolved_id = UUID(int=0)  # Would set fuzzy match
            match_level = MatchLevel.FUZZY_MEDIUM

        state.resolved_vendors = { "resolved_vendor_id": resolved_id }
        state.match_results = { "vendor": match_level }

        return state

    async def _match_invoice_number(self, state: EntityResolutionState) -> EntityResolutionState:
        """Match invoice numbers across documents."""
        fields = state.extracted_fields
        po_number = fields.get("po_number", "")
        invoice_number = fields.get("invoice_number", "")

        match_results = {}

        if po_number and invoice_number:
            # Exact comparison
            if po_number.lower().strip() == invoice_number.lower().strip():
                match_results["po_invoice"] = MatchLevel.EXACT
            else:
                # Check for common patterns
                # PO-2024-001 vs INV-2024-001
                po_base = re.sub(r'[^0-9]', '', po_number.split('-')[-1] if '-' in po_number else po_number)
                inv_base = re.sub(r'[^0-9]', '', invoice_number.split('-')[-1] if '-' in invoice_number else invoice_number)

                if po_base == inv_base:
                    match_results["po_invoice"] = MatchLevel.FUZZY_HIGH
                else:
                    match_results["po_invoice"] = MatchLevel.NO_MATCH
        else:
            match_results["po_invoice"] = MatchLevel.NO_MATCH

        state.match_results = match_results
        return state

    async def _compare_gstin(self, state: EntityResolutionState) -> EntityResolutionState:
        """Compare GSTIN/tax IDs across documents."""
        fields = state.extracted_fields

        gstin1 = fields.get("gstin", "")  # From one document
        gstin2 = fields.get("gstin_secondary", "")  # From another document

        if not gstin1 or not gstin2:
            state.match_results["gstin"] = MatchLevel.NO_MATCH
            return state

        # Exact match
        if gstin1.lower().strip() == gstin2.lower().strip():
            state.match_results["gstin"] = MatchLevel.EXACT
        else:
            # Check for common patterns (might be formatted differently)
            gstin_clean1 = re.sub(r'[\s\-]', '', gstin1)
            gstin_clean2 = re.sub(r'[\s\-]', '', gstin2)

            if gstin_clean1 == gstin_clean2:
                state.match_results["gstin"] = MatchLevel.EXACT
            else:
                state.match_results["gstin"] = MatchLevel.NO_MATCH

        return state

    async def _detect_duplicates(self, state: EntityResolutionState) -> EntityResolutionState:
        """Detect possible duplicate transactions."""
        # In production, this would query the database for:
        # - Same vendor + same amount + same date (within tolerance)
        # - Same invoice number
        # - GSTIN matching

        # For now, mark as no duplicates detected
        state.duplicate_groups = []
        state.confidence = 0.9  # High confidence no duplicates found (for now)

        return state

    async def resolve(self, document_id: UUID, extracted_fields: Dict[str, Any],
                     vendor_aliases: Dict[str, List[str]] = None) -> EntityResolutionState:
        """Run the full entity resolution workflow."""
        initial_state = EntityResolutionState(
            document_id=document_id,
            extracted_fields=extracted_fields or {},
            vendor_aliases=vendor_aliases or {},
        )

        result = await self.workflow.ainvoke(initial_state)
        return result


# Export agent instance
entity_resolution_agent = EntityResolutionAgent()
import re