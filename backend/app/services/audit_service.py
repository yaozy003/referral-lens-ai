import json
import uuid
from sqlalchemy.orm import Session

from app.repositories.tables import AuditEventRecord


class AuditService:
    def __init__(self, db: Session):
        self.db = db

    def record(self, event_type: str, case_id: str | None = None, payload: dict | None = None) -> AuditEventRecord:
        event = AuditEventRecord(
            id=str(uuid.uuid4()),
            case_id=case_id,
            event_type=event_type,
            payload_json=json.dumps(payload or {}, default=str),
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event
