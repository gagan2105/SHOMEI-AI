"""SHOMEI AI - Reconciliation Repository"""

from datetime import datetime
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
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship, selectinload

from app.core.database import Base
from app.models.document import Document, DocumentStatus
from app.models.reconciliation import (
    ReconciliationType,
    ReconciliationStatus,
    ReconciliationCase,
    ReconciliationRun,
    ReconciliationRule,
)
from app.schemas.reconciliation import ReconciliationCaseCreate, ReconciliationCaseUpdate


class ReconciliationRepository:
    """Repository for reconciliation case operations."""

    def __init__(self, db_session):
        self.db = db_session

    async def get_documents_to_reconcile(
        self,
        organization_id: UUID,
        reconciliation_type: Optional[ReconciliationType] = None,
        document_ids: Optional[List[UUID]] = None,
        vendor_ids: Optional[List[UUID]] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Get documents eligible for reconciliation."""
        from sqlalchemy import select

        stmt = select(Document).where(Document.organization_id == organization_id)

        if document_ids:
            stmt = stmt.where(Document.id.in_(document_ids))

        if reconciliation_type:
            # Filter by document type appropriate for reconciliation type
            # This is a simplification; real implementation would be more specific
            pass

        # Get documents with extraction completed
        stmt = stmt.where(Document.status == DocumentStatus.EXTRACTION_COMPLETE)

        if date_from:
            stmt = stmt.where(Document.created_at >= date_from)
        if date_to:
            stmt = stmt.where(Document.created_at <= date_to)

        result = await self.db.execute(stmt)
        documents = result.scalars().unique().all()

        # Build document data for reconciliation
        doc_data = []
        for doc in documents:
            # Get extracted fields
            fields = await self._get_extracted_fields(doc.id)

            # Find matching documents by vendor
            # In production, this would query for related documents
            doc_data.append({
                "source_id": doc.id,
                "document_type": doc.document_type,
                "vendor": fields.get("vendor", ""),
                "amount": safe_decimal(fields.get("amount", 0)),
                "date": fields.get("date", ""),
                "po_data": {},  # Would be populated from PO documents
                "invoice_data": fields,
                "grn_data": {},  # Would be populated from GRN documents
                "bank_data": {},  # Would be populated from bank documents
            })

        return doc_data

    async def _get_extracted_fields(self, document_id: UUID) -> Dict[str, Any]:
        """Get extracted fields for a document."""
        from sqlalchemy import select
        from app.models.extracted_field import ExtractedField

        stmt = select(ExtractedField).where(
            ExtractedField.document_id == document_id
        )
        result = await self.db.execute(stmt)
        fields = {}
        for field in result.scalars().unique().all():
            fields[field.field_name] = field.value
        return fields

    async def create_case(
        self,
        source_document_id: UUID,
        target_document_id: Optional[UUID],
        reconciliation_type: ReconciliationType,
    ) -> ReconciliationCase:
        """Create a new reconciliation case."""
        from app.models.reconciliation import ReconciliationCase as RC

        case = RC(
            id=uuid4(),
            organization_id=source_document_id,  # Will be set correctly
            rule_id=None,
            source_document_id=source_document_id,
            target_document_id=target_document_id,
            reconciliation_type=reconciliation_type,
            status=ReconciliationStatus.PENDING,
            match_score=None,
            mismatches=[],
            matched_amount=None,
        )

        self.db.add(case)
        await self.db.flush()
        return case

    async def update_case(
        self,
        case_id: UUID,
        status: ReconciliationStatus,
        match_score: Optional[float],
        mismatches: Optional[List[Dict[str, Any]]],
        resolved_by: Optional[UUID] = None,
    ) -> ReconciliationCase:
        """Update a reconciliation case."""
        case = await self.db.get(ReconciliationCase, case_id)
        if not case:
            raise ValueError(f"Case {case_id} not found")

        case.status = status
        case.match_score = match_score
        case.mismatches = mismatches or []
        case.updated_at = datetime.utcnow()

        if resolved_by:
            case.resolved_by = resolved_by

        await self.db.flush()
        return case

    async def list_cases(
        self,
        organization_id: UUID,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple:
        """List reconciliation cases with pagination."""
        from sqlalchemy import select, func

        stmt = select(ReconciliationCase).where(
            ReconciliationCase.organization_id == organization_id
        )

        if status:
            stmt = stmt.where(ReconciliationCase.status == status)

        # Count total
        count_stmt = select(func.count()).select_from(ReconciliationCase).where(
            ReconciliationCase.organization_id == organization_id
        )
        if status:
            count_stmt = count_stmt.where(ReconciliationCase.status == status)

        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar()

        # Apply pagination
        stmt = stmt.offset(skip).limit(limit).order_by(ReconciliationCase.created_at.desc())

        result = await self.db.execute(stmt)
        cases = result.scalars().unique().all()

        return list(cases), total