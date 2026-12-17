"""SHOMEI AI - Document Services"""

import asyncio
import hashlib
import os
import tempfile
from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID

from PIL import Image
import pandas as pd

from app.core.config import settings
from app.core.database import get_db_context
from app.core.security import verify_token
from app.core.ocr import PaddleOCREngine
from app.ai.slm_extractor import SLMFieldExtractor
from app.repositories.document import DocumentRepository
from app.utils.validators import validate_financial_fields


class DocumentProcessor:
    """Handles the full document intelligence pipeline."""

    def __init__(self, db_context):
        self.db_context = db_context
        self.ocr_engine = PaddleOCREngine(language=settings.PADDLE_OCR_LANG, use_gpu=settings.PADDLE_OCR_USE_GPU)
        self.slm_extractor = SLMFieldExtractor(model_name=settings.SLM_BASE_MODEL, device=settings.SLM_DEVICE)

    async def process_document_upload(
        self,
        file_content: bytes,
        filename: str,
        content_type: str,
        description: Optional[str],
        document_type: Optional[str],
        organization_id: UUID,
        uploaded_by: UUID,
        background_tasks: Optional[BackgroundTasks] = None,
    ) -> Dict[str, Any]:
        """Process a document upload through the full pipeline."""
        # Step 1: Generate SHA-256 hash
        sha256_hash = hashlib.sha256(file_content).hexdigest()

        # Step 2: Store original in private storage
        storage_path = await self._store_original(file_content, sha256_hash, content_type)

        # Step 3: Create document record
        async with self.db_context() as db:
            repo = DocumentRepository(db)
            document = await repo.create(
                filename=filename,
                original_filename=filename,
                content_type=content_type,
                file_size=len(file_content),
                document_type=document_type or DocumentType.OTHER,
                description=description,
                organization_id=organization_id,
                uploaded_by=uploaded_by,
                sha256_hash=sha256_hash,
                storage_path=storage_path,
            )

            # Step 4: OCR processing (background)
            if background_tasks:
                background_tasks.add_task(self._process_ocr_background, document.id, file_content)
            else:
                await self._process_ocr(document.id, file_content)

            return {
                "document": DocumentResponse.from_orm(document),
                "message": "Document uploaded and processing started",
            }

    async def _process_ocr(self, document_id: UUID, file_content: bytes):
        """Process OCR on document."""
        async with self.db_context() as db:
            repo = DocumentRepository(db)
            document = await repo.get_by_id(document_id)
            if not document:
                return

            # Update status to processing
            document.status = DocumentStatus.PROCESSING
            await repo.update(document)

            # Run OCR
            try:
                ocr_result = await self.ocr_engine.extract_text(file_content, document.document_type)

                # Store OCR result
                document.ocr_language = settings.PADDLE_OCR_LANG
                document.status = DocumentStatus.OCR_COMPLETE
                document.processed_at = datetime.utcnow()
                document.extracted_fields = ocr_result.get("fields", {})
                document.confidence_score = Decimal(str(ocr_result.get("confidence", 0)))
                await repo.update(document)

                # Step 5: SLM field extraction
                await self._run_slm_extraction(document.id, file_content)

            except Exception as e:
                document.status = DocumentStatus.FAILED
                document.processing_error = str(e)
                await repo.update(document)

    async def _process_ocr_background(
        self, document_id: UUID, file_content: bytes
    ):
        """Background OCR processing (for FastAPI background tasks)."""
        try:
            await self._process_ocr(document_id, file_content)
        except Exception as e:
            # Log error
            import traceback
            traceback.print_exc()

    async def _run_slm_extraction(
        self, document_id: UUID, file_content: bytes
    ):
        """Run Small Language Model field extraction."""
        async with self.db_context() as db:
            repo = DocumentRepository(db)
            document = await repo.get_by_id(document_id)
            if not document or not document.extracted_fields:
                return

            try:
                # Get raw text from OCR
                raw_text = document.extracted_fields.get("raw_text", "")

                # Run SLM extraction
                slm_result = await self.slm_extractor.extract_fields(
                    raw_text=raw_text,
                    document_type=document.document_type,
                )

                # Update extracted fields
                extracted = slm_result.get("extracted_fields", {})
                document.extracted_fields = extracted
                document.confidence_score = Decimal(str(slm_result.get("confidence", 0)))
                document.status = DocumentStatus.EXTRACTION_COMPLETE
                document.processed_at = datetime.utcnow()
                await repo.update(document)

                # Step 6: Validate extracted fields
                await self._validate_fields(document.id, db)

            except Exception as e:
                document.status = DocumentStatus.FAILED
                document.processing_error = f"SLM extraction error: {str(e)}"
                await repo.update(document)

    async def _validate_fields(self, document_id: UUID, db):
        """Validate extracted fields using deterministic rules."""
        async with self.db_context() as session_db:
            repo = DocumentRepository(session_db)
            document = await repo.get_by_id(document_id)
            if not document or not document.extracted_fields:
                return

            try:
                validation_result = await validate_financial_fields(
                    extracted_fields=document.extracted_fields,
                    document_type=document.document_type,
                )

                document.extracted_fields["validation_status"] = validation_result.get(
                    "status", "pending"
                )
                document.extracted_fields["validation_error"] = validation_result.get(
                    "error", None
                )
                document.confidence_score = Decimal(
                    str(validation_result.get("confidence", 0))
                )
                await repo.update(document)

            except Exception as e:
                document.extracted_fields["validation_status"] = "failed"
                document.extracted_fields["validation_error"] = str(e)
                await repo.update(document)

    async def _store_original(
        self, file_content: bytes, sha256_hash: str, content_type: str
    ) -> str:
        """Store the immutable original document in private object storage."""
        import aiohttp

        storage_dir = f"storage/documents/{sha256_hash[:8]}"
        os.makedirs(storage_dir, exist_ok=True)
        file_path = f"{storage_dir}/{sha256_hash}.bin"

        # Write file locally (in production, this would be S3)
        with open(file_path, "wb") as f:
            f.write(file_content)

        # Also upload to S3-compatible storage if configured
        if settings.STORAGE_ENDPOINT:
            await self._upload_to_s3(file_content, sha256_hash, content_type)

        return file_path

    async def _upload_to_s3(
        self, file_content: bytes, sha256_hash: str, content_type: str
    ):
        """Upload to S3-compatible storage."""
        import aiohttp

        async with aiohttp.ClientSession() as session:
            async with session.put(
                f"{settings.STORAGE_ENDPOINT}/{settings.STORAGE_BUCKET}/documents/{sha256_hash}.bin",
                data=file_content,
                headers={"x-amz-server-side-encryption": "AES256"},
            ) as resp:
                if resp.status != 200:
                    # Continue even if S3 upload fails - local copy is primary
                    pass


# Export processor instance factory
def get_document_processor(db_context) -> DocumentProcessor:
    return DocumentProcessor(db_context)