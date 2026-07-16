from app.models.evidence import EvidenceStatus
from app.models.referral import CompletenessCheck, ReferralAnalysis


REQUIRED_FIELDS: dict[str, str] = {
    "patient_name": "Patient name present",
    "date_of_birth": "Date of birth present",
    "referring_clinician": "Referring clinician present",
    "reason_for_referral": "Reason for referral present",
    "patient_contact": "Contact details present",
    "investigations": "Relevant investigation attached",
    "medications": "Medication information present",
    "allergies": "Allergy information present",
}


class CompletenessService:
    def run(self, analysis: ReferralAnalysis) -> list[CompletenessCheck]:
        results: list[CompletenessCheck] = []
        for field_name, label in REQUIRED_FIELDS.items():
            extracted = getattr(analysis, field_name)
            complete = extracted.status == EvidenceStatus.SUPPORTED and extracted.value not in (None, "", [])
            results.append(
                CompletenessCheck(
                    field=field_name,
                    label=label,
                    status="complete" if complete else "missing",
                    detail=None if complete else "Not found as supported evidence in uploaded documents.",
                )
            )
        return results
