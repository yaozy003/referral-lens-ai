from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.referral import AnswerResponse, QuestionRequest
from app.repositories.tables import CaseRecord
from app.services.question_service import QuestionService

router = APIRouter(prefix="/cases/{case_id}/questions", tags=["questions"])


@router.post("", response_model=AnswerResponse)
async def ask_question(case_id: str, request: QuestionRequest, db: Session = Depends(get_db)) -> AnswerResponse:
    if not db.get(CaseRecord, case_id):
        raise HTTPException(status_code=404, detail="Case not found")
    return await QuestionService(db).answer(case_id, request.question)
