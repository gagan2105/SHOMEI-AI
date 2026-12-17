"""SHOMEI AI - Reconciliation Routes"""

from fastapi import APIRouter, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from uuid import UUID

from app.reconciliation.matcher import reconcile_invoices, matcher
from app.schemas.reconciliation import (
    ReconciliationType,
    ReconciliationStatus,
    MismatchType,
    ReconciliationCaseCreate,
    ReconciliationCaseResponse,
    ReconciliationRunRequest,
    ReconciliationRunResponse,
    ReconciliationSummary,
    MismatchDetail,
)
from app.core.config import settings
from app.core.database import get_db_context
from app.core.permissions import get_permission_context, Role, Permission
from app.repositories.reconciliation import ReconciliationRepository
from typing import AsyncGenerator


router = APIRouter()


class RunReconciliationRequest(BaseModel):
    """Request to run reconciliation."""
    reconciliation_type: Optional[ReconciliationType] = None
    rule_ids: Optional[List[UUID]] = None
    document_ids: Optional[List[UUID]] = None
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    vendor_ids: Optional[List[UUID]] = None
    force_rerun: bool = False


@router.post(
    "/reconciliation/run",
    response_model=ReconciliationRunResponse,
    tags=["Reconciliation"],
    summary="Run reconciliation workflow",
)
async def run_reconciliation(
    request: RunReconciliationRequest,
    background_tasks: BackgroundTasks,
    organization_id: UUID = ...,
    current_user: dict = ...,
    db: ... = ...,
):
    """Run the reconciliation workflow to match documents."""
    try:
        async with get_db_context() as session_db:
            repo = ReconciliationRepository(session_db)

            # Get documents to reconcile
            documents = await repo.get_documents_to_reconcile(
                organization_id,
                request.reconciliation_type,
                request.document_ids,
                request.vendor_ids,
                request.date_from,
                request.date_to,
            )

            if not documents:
                return ReconciliationRunResponse(
                    run_id=UUID(int=0),
                    total_cases=0,
                    matched=0,
                    partial_matches=0,
                    mismatches=0,
                    unmatched=0,
                    processing_time_ms=0,
                    created_at=datetime.utcnow(),
                )

            # Run reconciliation on each pair
            cases_created = 0
            matched = 0
            partial_matches = 0
            mismatches = 0
            unmatched = 0
            start_time = datetime.utcnow()

            for doc_pair in documents:
                # Create reconciliation case
                case = await repo.create_case(
                    source_document_id=doc_pair["source_id"],
                    target_document_id=doc_pair.get("target_id"),
                    reconciliation_type=request.reconciliation_type,
                )

                # Run reconciliation
                result = reconcile_invoices(
                    po_data=doc_pair.get("po_data", {}),
                    invoice_data=doc_pair.get("invoice_data", {}),
                    grn_data=doc_pair.get("grn_data"),
                    bank_data=doc_pair.get("bank_data"),
                )

                # Update case with results
                await repo.update_case(
                    case_id=case.id,
                    status=ReconciliationStatus(result["status"]),
                    match_score=result.get("match_score"),
                    mismatches=result.get("mismatched_fields", []),
                    resolved_by=current_user.get("user_id"),
                )

                cases_created += 1

                # Count results
                status = result.get("status", "unmatched")
                if status == "matched":
                    matched += 1
                elif status == "partial_match":
                    partial_matches += 1
                elif status == "mismatch":
                    mismatches += 1
                else:
                    unmatched += 1

            end_time = datetime.utcnow()
            processing_time = int((end_time - start_time).total_seconds() * 1000)

            return ReconciliationRunResponse(
                run_id=UUID(int=1),  # In real impl, generate proper ID
                total_cases=cases_created,
                matched=matched,
                partial_matches=partial_matches,
                mismatches=mismatches,
                unmatched=unmatched,
                processing_time_ms=processing_time,
                created_at=datetime.utcnow(),
            )

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/reconciliation/cases",
    response_model=...,
    tags=["Reconciliation"],
    summary="List reconciliation cases",
)
async def list_reconciliation_cases(
    pagination: ... = ...,
    status: Optional[str] = ...,
    organization_id: UUID = ...,
    current_user: dict = ...,
    db: ... = ...,
):
    """List reconciliation cases with filtering."""
    try:
        async with get_db_context() as session_db:
            repo = ReconciliationRepository(session_db)
            cases, total = await repo.list_cases(
                organization_id=organization_id,
                status=status,
                skip=(pagination.page - 1) * pagination.page_size,
                limit=pagination.page_size,
            )
            return {
                "cases": cases,
                "total": total,
                "page": pagination.page,
                "page_size": pagination.page_size,
                "total_pages": (total + pagination.page_size - 1) // pagination.page_size,
            }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/reconciliation/cases/{case_id}",
    response_model=...,
    tags=["Reconciliation"],
    summary="Get reconciliation case details",
)
async def get_reconciliation_case(
    case_id: UUID,
    organization_id: UUID = ...,
    current_user: dict = ...,
    db: ... = ...,
):
    """Get a specific reconciliation case."""
    try:
        async with get_db_context() as session_db:
            repo = ReconciliationRepository(session_db)
            case = await repo.get_case(case_id)
            if not case:
                raise HTTPException(status_code=404, detail="Reconciliation case not found")
            if case.organization_id != organization_id:
                raise HTTPException(status_code=403, detail="Access denied")
            return case
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))