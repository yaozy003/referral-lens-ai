from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class EvidenceStatus(str, Enum):
    SUPPORTED = "supported"
    MISSING = "missing"
    UNCERTAIN = "uncertain"


class Evidence(BaseModel):
    document_id: str
    document_name: str
    page: int = Field(ge=1)
    chunk_id: str
    quote: str


class ExtractedField(BaseModel):
    value: Any | None = None
    status: EvidenceStatus
    evidence: list[Evidence] = Field(default_factory=list)
