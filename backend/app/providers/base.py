from abc import ABC, abstractmethod
from app.models.evidence import ExtractedField


class AIProvider(ABC):
    name: str

    @abstractmethod
    async def extract_field(self, field_name: str, query: str, chunks: list[dict]) -> ExtractedField:
        """Extract one structured field from retrieved chunks."""

    @abstractmethod
    async def answer_question(self, question: str, chunks: list[dict]) -> dict:
        """Return a source-grounded answer or an abstention."""
