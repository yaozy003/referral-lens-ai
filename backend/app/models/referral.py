from datetime import datetime
from pydantic import BaseModel, Field

from app.models.evidence import Evidence, ExtractedField


class ReferralAnalysis(BaseModel):
    patient_name: ExtractedField
    date_of_birth: ExtractedField
    patient_contact: ExtractedField
    reason_for_referral: ExtractedField
    symptoms: ExtractedField
    medical_history: ExtractedField
    medications: ExtractedField
    allergies: ExtractedField
    investigations: ExtractedField
    referring_clinician: ExtractedField
    requested_service: ExtractedField


class CompletenessCheck(BaseModel):
    field: str
    label: str
    status: str = Field(pattern="^(complete|missing)$")
    detail: str | None = None


class CaseCreate(BaseModel):
    title: str = "Synthetic referral case"


class CaseResponse(BaseModel):
    id: str
    title: str
    created_at: datetime


class DocumentResponse(BaseModel):
    id: str
    case_id: str
    filename: str
    content_type: str
    page_count: int
    chunks_created: int = 0


class AnalysisResponse(BaseModel):
    id: str
    case_id: str
    model_name: str
    analysis: ReferralAnalysis
    completeness_checks: list[CompletenessCheck]
    created_at: datetime


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class AnswerResponse(BaseModel):
    answer: str
    supported: bool
    evidence: list[Evidence]


class ReviewPatch(BaseModel):
    field_name: str
    original_value: object | None = None
    reviewed_value: object | None = None
    review_status: str = Field(pattern="^(accepted|corrected|incorrect|commented)$")
    review_comment: str = ""


class ReviewResponse(BaseModel):
    id: str
    case_id: str
    field_name: str
    review_status: str
    review_comment: str
    created_at: datetime


class AuditEvent(BaseModel):
    id: str
    case_id: str | None
    event_type: str
    payload: dict
    created_at: datetime
