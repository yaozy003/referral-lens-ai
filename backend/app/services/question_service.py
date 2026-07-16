from sqlalchemy.orm import Session

from app.models.referral import AnswerResponse
from app.providers.factory import get_ai_provider
from app.services.audit_service import AuditService
from app.services.retrieval_service import RetrievalService


class QuestionService:
    def __init__(self, db: Session):
        self.db = db
        self.retrieval = RetrievalService(db)
        self.provider = get_ai_provider()

    async def answer(self, case_id: str, question: str) -> AnswerResponse:
        chunks = self.retrieval.search(case_id, question, top_k=5)
        result = await self.provider.answer_question(question, chunks)
        response = AnswerResponse.model_validate(result)
        AuditService(self.db).record(
            "question_answered",
            case_id=case_id,
            payload={"question": question, "supported": response.supported, "evidence_count": len(response.evidence)},
        )
        return response
