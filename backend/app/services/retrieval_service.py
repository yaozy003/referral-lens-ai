import json
import re
from sqlalchemy.orm import Session

from app.repositories.tables import ChunkRecord
from app.services.embedding_service import LocalEmbeddingService


class RetrievalService:
    def __init__(self, db: Session):
        self.db = db
        self.embedder = LocalEmbeddingService()

    def search(self, case_id: str, query: str, top_k: int = 5) -> list[dict]:
        query_embedding = self.embedder.embed(query)
        query_terms = set(re.findall(r"[a-zA-Z0-9]+", query.lower()))
        records = self.db.query(ChunkRecord).filter(ChunkRecord.case_id == case_id).all()
        scored: list[tuple[float, ChunkRecord]] = []
        for record in records:
            embedding = json.loads(record.embedding_json)
            vector_score = self.embedder.similarity(query_embedding, embedding)
            text_terms = set(re.findall(r"[a-zA-Z0-9]+", record.text.lower()))
            term_score = len(query_terms & text_terms) / max(len(query_terms), 1)
            score = (0.72 * vector_score) + (0.28 * term_score)
            scored.append((score, record))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [self._to_dict(record, score) for score, record in scored[:top_k]]

    def chunks_by_id(self, case_id: str) -> dict[str, str]:
        records = self.db.query(ChunkRecord).filter(ChunkRecord.case_id == case_id).all()
        return {record.id: record.text for record in records}

    def chunk_records_by_id(self, case_id: str) -> dict[str, ChunkRecord]:
        records = self.db.query(ChunkRecord).filter(ChunkRecord.case_id == case_id).all()
        return {record.id: record for record in records}

    def _to_dict(self, record: ChunkRecord, score: float) -> dict:
        return {
            "id": record.id,
            "case_id": record.case_id,
            "document_id": record.document_id,
            "document_name": record.document_name,
            "page": record.page,
            "paragraph_index": record.paragraph_index,
            "text": record.text,
            "score": score,
        }
