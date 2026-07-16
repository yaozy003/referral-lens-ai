import json
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.referral import AuditEvent, CaseCreate, CaseResponse, ReviewPatch, ReviewResponse
from app.repositories.tables import AuditEventRecord, CaseRecord, ReviewRecord
from app.services.audit_service import AuditService

router = APIRouter(prefix="/cases", tags=["cases"])


@router.post("", response_model=CaseResponse)
def create_case(request: CaseCreate, db: Session = Depends(get_db)) -> CaseResponse:
    case = CaseRecord(id=str(uuid.uuid4()), title=request.title)
    db.add(case)
    db.commit()
    db.refresh(case)
    AuditService(db).record("case_created", case_id=case.id, payload={"title": case.title})
    return CaseResponse(id=case.id, title=case.title, created_at=case.created_at)


@router.get("", response_model=list[CaseResponse])
def list_cases(db: Session = Depends(get_db)) -> list[CaseResponse]:
    records = db.query(CaseRecord).order_by(CaseRecord.created_at.desc()).all()
    return [CaseResponse(id=item.id, title=item.title, created_at=item.created_at) for item in records]


@router.patch("/{case_id}/review", response_model=ReviewResponse)
def save_review(case_id: str, request: ReviewPatch, db: Session = Depends(get_db)) -> ReviewResponse:
    if not db.get(CaseRecord, case_id):
        raise HTTPException(status_code=404, detail="Case not found")
    record = ReviewRecord(
        id=str(uuid.uuid4()),
        case_id=case_id,
        field_name=request.field_name,
        original_value_json=json.dumps(request.original_value),
        reviewed_value_json=json.dumps(request.reviewed_value),
        review_status=request.review_status,
        review_comment=request.review_comment,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    AuditService(db).record(
        "human_review_saved",
        case_id=case_id,
        payload={"field_name": request.field_name, "review_status": request.review_status},
    )
    return ReviewResponse(
        id=record.id,
        case_id=case_id,
        field_name=record.field_name,
        review_status=record.review_status,
        review_comment=record.review_comment,
        created_at=record.created_at,
    )


@router.get("/{case_id}/audit-events", response_model=list[AuditEvent])
def audit_events(case_id: str, db: Session = Depends(get_db)) -> list[AuditEvent]:
    records = (
        db.query(AuditEventRecord)
        .filter(AuditEventRecord.case_id == case_id)
        .order_by(AuditEventRecord.created_at.asc())
        .all()
    )
    return [
        AuditEvent(
            id=record.id,
            case_id=record.case_id,
            event_type=record.event_type,
            payload=json.loads(record.payload_json),
            created_at=record.created_at,
        )
        for record in records
    ]
