from app.models.evidence import EvidenceStatus
from app.models.referral import ReferralAnalysis
from app.repositories.tables import ChunkRecord


def normalize(text: str) -> str:
    return " ".join(text.split())


class EvidenceValidator:
    def validate(self, analysis: ReferralAnalysis, chunks_by_id: dict[str, ChunkRecord]) -> ReferralAnalysis:
        for field_name in analysis.__class__.model_fields:
            extracted = getattr(analysis, field_name)
            valid_evidence = []
            for evidence in extracted.evidence:
                source = chunks_by_id.get(evidence.chunk_id)
                if not source:
                    continue
                if source.document_id != evidence.document_id or source.page != evidence.page:
                    continue
                if evidence.quote and normalize(evidence.quote) in normalize(source.text):
                    valid_evidence.append(evidence)
            extracted.evidence = valid_evidence
            if extracted.status == EvidenceStatus.SUPPORTED and not valid_evidence:
                extracted.status = EvidenceStatus.UNCERTAIN
        return analysis
