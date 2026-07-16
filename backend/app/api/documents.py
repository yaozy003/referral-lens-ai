from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.referral import DocumentResponse
from app.repositories.tables import CaseRecord, DocumentRecord
from app.services.document_service import DocumentService

router = APIRouter(prefix="/cases/{case_id}/documents", tags=["documents"])


@router.post("", response_model=DocumentResponse)
async def upload_document(case_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)) -> DocumentResponse:
    if not db.get(CaseRecord, case_id):
        raise HTTPException(status_code=404, detail="Case not found")
    content = await file.read()
    try:
        document, chunks_created = DocumentService(db).ingest(
            case_id=case_id,
            filename=file.filename or "document.pdf",
            content_type=file.content_type or "application/octet-stream",
            content=content,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return DocumentResponse(
        id=document.id,
        case_id=document.case_id,
        filename=document.filename,
        content_type=document.content_type,
        page_count=document.page_count,
        chunks_created=chunks_created,
    )


@router.get("", response_model=list[DocumentResponse])
def list_documents(case_id: str, db: Session = Depends(get_db)) -> list[DocumentResponse]:
    records = db.query(DocumentRecord).filter(DocumentRecord.case_id == case_id).order_by(DocumentRecord.uploaded_at.asc()).all()
    return [
        DocumentResponse(
            id=record.id,
            case_id=record.case_id,
            filename=record.filename,
            content_type=record.content_type,
            page_count=record.page_count,
            chunks_created=0,
        )
        for record in records
    ]
