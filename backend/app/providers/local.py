import re
from collections.abc import Callable

from app.models.evidence import Evidence, EvidenceStatus, ExtractedField
from app.providers.base import AIProvider


def clean_value(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip(" .;\n\t")


def first_match(patterns: list[str], text: str, flags: int = re.IGNORECASE) -> str | None:
    for pattern in patterns:
        match = re.search(pattern, text, flags)
        if match:
            return clean_value(match.group(1))
    return None


class LocalHeuristicProvider(AIProvider):
    name = "local-heuristic-provider"

    async def extract_field(self, field_name: str, query: str, chunks: list[dict]) -> ExtractedField:
        text = "\n".join(chunk["text"] for chunk in chunks)
        extractors: dict[str, Callable[[str], object | None]] = {
            "patient_name": self._patient_name,
            "date_of_birth": self._date_of_birth,
            "patient_contact": self._patient_contact,
            "reason_for_referral": self._reason_for_referral,
            "symptoms": self._symptoms,
            "medical_history": self._medical_history,
            "medications": self._medications,
            "allergies": self._allergies,
            "investigations": self._investigations,
            "referring_clinician": self._referring_clinician,
            "requested_service": self._requested_service,
        }
        value = extractors[field_name](text)
        if value in (None, "", []):
            return ExtractedField(value=None, status=EvidenceStatus.MISSING, evidence=[])

        evidence = self._find_evidence(value, chunks)
        status = EvidenceStatus.SUPPORTED if evidence else EvidenceStatus.UNCERTAIN
        return ExtractedField(value=value, status=status, evidence=evidence[:2])

    async def answer_question(self, question: str, chunks: list[dict]) -> dict:
        question_l = question.lower()
        if "investigation" in question_l or "test" in question_l or "completed" in question_l:
            investigations = self._investigations("\n".join(chunk["text"] for chunk in chunks))
            evidence = self._find_evidence(investigations, chunks) if investigations else []
            if investigations and evidence:
                return {
                    "answer": f"{investigations}.",
                    "supported": True,
                    "evidence": [item.model_dump() for item in evidence[:2]],
                }
        if "medication" in question_l or "medicine" in question_l:
            medications = self._medications("\n".join(chunk["text"] for chunk in chunks))
            evidence = self._find_evidence(medications, chunks) if medications else []
            if medications and evidence:
                return {
                    "answer": f"The uploaded documents list: {'; '.join(medications)}.",
                    "supported": True,
                    "evidence": [item.model_dump() for item in evidence[:2]],
                }

        return {
            "answer": "The uploaded documents do not contain enough information to answer this question.",
            "supported": False,
            "evidence": [],
        }

    def _patient_name(self, text: str) -> str | None:
        return first_match([r"Patient(?: name)?:\s*([A-Z][A-Za-z '\-]+)", r"Re:\s*([A-Z][A-Za-z '\-]+),\s*DOB"], text)

    def _date_of_birth(self, text: str) -> str | None:
        return first_match([r"(?:DOB|Date of birth):\s*([0-9]{1,2}\s+[A-Za-z]+\s+[0-9]{4}|[0-9]{2}/[0-9]{2}/[0-9]{4})"], text)

    def _patient_contact(self, text: str) -> str | None:
        return first_match([r"(?:Patient contact|Contact number|Phone):\s*([0-9 +()-]{8,})"], text)

    def _reason_for_referral(self, text: str) -> str | None:
        return first_match([r"Reason for referral:\s*(.+)", r"Referral reason:\s*(.+)", r"Please review .*? for (.+?)\."], text)

    def _symptoms(self, text: str) -> str | None:
        return first_match([r"Presenting symptoms:\s*(.+)", r"Symptoms:\s*(.+)"], text)

    def _medical_history(self, text: str) -> str | None:
        return first_match([r"Relevant medical history:\s*(.+)", r"Medical history:\s*(.+)"], text)

    def _medications(self, text: str) -> list[str]:
        lines = [clean_value(line) for line in text.splitlines()]
        meds: list[str] = []
        in_section = False
        for line in lines:
            if re.match(r"Current medications?:", line, re.I):
                in_section = True
                after = clean_value(re.sub(r"Current medications?:", "", line, flags=re.I))
                if after and after.lower() not in {"none", "nil"}:
                    meds.extend(self._split_list(after))
                continue
            if in_section:
                if re.match(r"(Allergies|Medication reconciliation|Investigations|Relevant medical history|Referring clinician):", line, re.I):
                    break
                cleaned = clean_value(re.sub(r"^[-*]\s*", "", line))
                if cleaned:
                    meds.append(cleaned)
        return list(dict.fromkeys(meds))

    def _allergies(self, text: str) -> str | None:
        return first_match([r"Allergies:\s*(.+)", r"Known allergies:\s*(.+)"], text)

    def _investigations(self, text: str) -> str | None:
        if re.search(r"no investigation results were attached|no investigations? (?:were )?attached|no investigation results", text, re.I):
            return None
        value = first_match([r"Previous investigations:\s*(.+)", r"Investigations completed:\s*(.+)", r"Pathology summary:\s*(.+)"], text)
        if value:
            if re.search(r"no investigation results|not attached|none reported", value, re.I):
                return None
            return value
        tests: list[str] = []
        for pattern in [
            r"Full blood count(?: \(FBC\))?:\s*([^\n]+)",
            r"Liver function tests? \(?LFTs?\)?:\s*([^\n]+)",
            r"C-reactive protein \(?CRP\)?:\s*([^\n]+)",
            r"Abdominal ultrasound:\s*([^\n]+)",
        ]:
            match = re.search(pattern, text, re.I)
            if match:
                tests.append(clean_value(match.group(0)))
        return "; ".join(tests) if tests else None

    def _referring_clinician(self, text: str) -> str | None:
        return first_match([r"Referring clinician:\s*(.+)", r"From:\s*(Dr\.\s*[A-Z][A-Za-z '\-]+)"], text)

    def _requested_service(self, text: str) -> str | None:
        return first_match([r"Requested service:\s*(.+)", r"Service requested:\s*(.+)"], text)

    def _split_list(self, value: str) -> list[str]:
        return [clean_value(item) for item in re.split(r";|,", value) if clean_value(item)]

    def _find_evidence(self, value: object | None, chunks: list[dict]) -> list[Evidence]:
        if value is None:
            return []
        needles = value if isinstance(value, list) else [str(value)]
        evidence: list[Evidence] = []
        for needle in needles:
            if not needle:
                continue
            simplified = clean_value(str(needle)).lower()
            for chunk in chunks:
                chunk_text = clean_value(chunk["text"])
                chunk_lower = chunk_text.lower()
                quote = None
                if simplified and simplified in chunk_lower:
                    start = chunk_lower.index(simplified)
                    quote = chunk_text[max(0, start - 80) : min(len(chunk_text), start + len(simplified) + 80)]
                else:
                    keyword_hits = [token for token in re.findall(r"[a-zA-Z]{4,}", simplified) if token.lower() in chunk_lower]
                    if len(keyword_hits) >= 2:
                        quote = chunk_text[:300]
                if quote:
                    evidence.append(
                        Evidence(
                            document_id=chunk["document_id"],
                            document_name=chunk["document_name"],
                            page=chunk["page"],
                            chunk_id=chunk["id"],
                            quote=quote,
                        )
                    )
                    break
        return evidence
