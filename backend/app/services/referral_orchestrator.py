import json
import uuid
from sqlalchemy.orm import Session

from app.models.referral import AnalysisResponse
from app.providers.factory import get_ai_provider
from app.repositories.tables import AnalysisRecord
from app.services.audit_service import AuditService
from app.services.completeness_service import CompletenessService
from app.services.evidence_validator import EvidenceValidator
from app.services.extraction_service import ExtractionService
from app.services.retrieval_service import RetrievalService


class ReferralOrchestrator:
    def __init__(self, db: Session):
        self.db = db
        self.retrieval = RetrievalService(db)
        self.provider = get_ai_provider()

    async def analyse(self, case_id: str) -> AnalysisResponse:
        extractor = ExtractionService(self.retrieval, self.provider)
        analysis = await extractor.extract(case_id)
        analysis = EvidenceValidator().validate(analysis, self.retrieval.chunk_records_by_id(case_id))
        checks = CompletenessService().run(analysis)

        record = AnalysisRecord(
            id=str(uuid.uuid4()),
            case_id=case_id,
            analysis_json=analysis.model_dump_json(),
            checks_json=json.dumps([check.model_dump() for check in checks]),
            model_name=self.provider.name,
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        AuditService(self.db).record(
            "case_analysed",
            case_id=case_id,
            payload={"analysis_id": record.id, "model_name": self.provider.name, "complete_checks": sum(1 for item in checks if item.status == "complete")},
        )
        return AnalysisResponse(
            id=record.id,
            case_id=case_id,
            model_name=self.provider.name,
            analysis=analysis,
            completeness_checks=checks,
            created_at=record.created_at,
        )

    def latest_analysis(self, case_id: str) -> AnalysisResponse | None:
        record = (
            self.db.query(AnalysisRecord)
            .filter(AnalysisRecord.case_id == case_id)
            .order_by(AnalysisRecord.created_at.desc())
            .first()
        )
        if not record:
            return None
        return AnalysisResponse(
            id=record.id,
            case_id=record.case_id,
            model_name=record.model_name,
            analysis=json.loads(record.analysis_json),
            completeness_checks=json.loads(record.checks_json),
            created_at=record.created_at,
        )
