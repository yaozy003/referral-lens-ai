import json
import re
import uuid
from pathlib import Path
from sqlalchemy.orm import Session

from app.config import get_settings
from app.repositories.tables import ChunkRecord, DocumentRecord
from app.services.audit_service import AuditService
from app.services.chunking_service import ChunkingService, PageText
from app.services.embedding_service import LocalEmbeddingService


class DocumentService:
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.chunker = ChunkingService()
        self.embedder = LocalEmbeddingService()

    def ingest(self, case_id: str, filename: str, content_type: str, content: bytes) -> tuple[DocumentRecord, int]:
        if content_type not in {"application/pdf", "application/octet-stream"} and not filename.lower().endswith(".pdf"):
            raise ValueError("Only PDF documents are supported")

        document_id = str(uuid.uuid4())
        case_dir = self.settings.storage_dir / "cases" / case_id / "documents"
        case_dir.mkdir(parents=True, exist_ok=True)
        safe_filename = re.sub(r"[^A-Za-z0-9_.-]+", "-", filename or "document.pdf")
        storage_path = case_dir / f"{document_id}-{safe_filename}"
        storage_path.write_bytes(content)

        pages = self._extract_pdf_pages(storage_path)
        document = DocumentRecord(
            id=document_id,
            case_id=case_id,
            filename=safe_filename,
            content_type="application/pdf",
            storage_path=str(storage_path),
            page_count=len(pages),
        )
        self.db.add(document)

        chunks_created = 0
        for chunk in self.chunker.chunk_pages(pages):
            chunk_id = f"{document_id}-p{chunk.page}-c{chunk.paragraph_index}"
            record = ChunkRecord(
                id=chunk_id,
                case_id=case_id,
                document_id=document_id,
                document_name=safe_filename,
                page=chunk.page,
                paragraph_index=chunk.paragraph_index,
                text=chunk.text,
                embedding_json=json.dumps(self.embedder.embed(chunk.text)),
            )
            self.db.add(record)
            chunks_created += 1

        self.db.commit()
        self.db.refresh(document)
        AuditService(self.db).record(
            "document_ingested",
            case_id=case_id,
            payload={"document_id": document_id, "filename": safe_filename, "page_count": len(pages), "chunks_created": chunks_created},
        )
        return document, chunks_created

    def _extract_pdf_pages(self, path: Path) -> list[PageText]:
        import fitz

        pages: list[PageText] = []
        with fitz.open(path) as doc:
            for index, page in enumerate(doc, start=1):
                text = page.get_text("text").strip()
                pages.append(PageText(page=index, text=text))
        return pages
