from app.models.referral import ReferralAnalysis
from app.providers.base import AIProvider
from app.services.retrieval_service import RetrievalService


FIELD_QUERIES: dict[str, str] = {
    "patient_name": "patient name date of birth referral letter",
    "date_of_birth": "date of birth DOB patient identifier",
    "patient_contact": "patient contact number phone mobile",
    "reason_for_referral": "reason for referral requested review clinical question",
    "symptoms": "presenting symptoms duration clinical presentation",
    "medical_history": "relevant medical history past medical history diagnoses",
    "medications": "current medications dose frequency medication list",
    "allergies": "allergies adverse reaction known allergies",
    "investigations": "previous investigations pathology report results ultrasound completed",
    "referring_clinician": "referring clinician GP doctor provider",
    "requested_service": "requested service specialty clinic department",
}


class ExtractionService:
    def __init__(self, retrieval: RetrievalService, provider: AIProvider):
        self.retrieval = retrieval
        self.provider = provider

    async def extract(self, case_id: str) -> ReferralAnalysis:
        values = {}
        for field_name, query in FIELD_QUERIES.items():
            chunks = self.retrieval.search(case_id, query, top_k=6)
            values[field_name] = await self.provider.extract_field(field_name, query, chunks)
        return ReferralAnalysis(**values)
