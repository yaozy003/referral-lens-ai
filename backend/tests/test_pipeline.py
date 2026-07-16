from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.config import get_settings
from app.database import Base, engine
from app.main import create_app


ROOT = Path(__file__).resolve().parents[2]


def setup_module() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    settings = get_settings()
    if settings.storage_dir.exists():
        for item in settings.storage_dir.glob("cases/*"):
            if item.is_dir():
                for child in item.rglob("*"):
                    if child.is_file():
                        child.unlink()


def upload_sample_case(client: TestClient) -> str:
    response = client.post("/api/v1/cases", json={"title": "Test referral"})
    assert response.status_code == 200
    case_id = response.json()["id"]
    for pdf in sorted((ROOT / "sample-data" / "case-001").glob("*.pdf")):
        with pdf.open("rb") as handle:
            upload = client.post(
                f"/api/v1/cases/{case_id}/documents",
                files={"file": (pdf.name, handle, "application/pdf")},
            )
        assert upload.status_code == 200
        assert upload.json()["chunks_created"] >= 1
    return case_id


def test_case_analysis_has_grounded_fields() -> None:
    client = TestClient(create_app())
    case_id = upload_sample_case(client)

    response = client.post(f"/api/v1/cases/{case_id}/analyse")
    assert response.status_code == 200
    payload = response.json()

    reason = payload["analysis"]["reason_for_referral"]
    assert reason["status"] == "supported"
    assert "Persistent lower abdominal pain" in reason["value"]
    assert reason["evidence"][0]["document_name"] == "gp-referral.pdf"
    assert reason["evidence"][0]["page"] == 1

    medications = payload["analysis"]["medications"]
    assert medications["status"] == "supported"
    assert "Metformin 500 mg twice daily" in medications["value"]

    checks = {item["field"]: item["status"] for item in payload["completeness_checks"]}
    assert checks["patient_name"] == "complete"
    assert checks["reason_for_referral"] == "complete"


def test_question_answering_abstains_without_evidence() -> None:
    client = TestClient(create_app())
    case_id = upload_sample_case(client)

    answer = client.post(
        f"/api/v1/cases/{case_id}/questions",
        json={"question": "What investigations have already been completed?"},
    )
    assert answer.status_code == 200
    assert answer.json()["supported"] is True
    assert answer.json()["evidence"]

    unsupported = client.post(
        f"/api/v1/cases/{case_id}/questions",
        json={"question": "What treatment plan should be recommended?"},
    )
    assert unsupported.status_code == 200
    assert unsupported.json()["supported"] is False
    assert unsupported.json()["answer"] == "The uploaded documents do not contain enough information to answer this question."


def test_human_review_and_audit_log() -> None:
    client = TestClient(create_app())
    case_id = upload_sample_case(client)
    client.post(f"/api/v1/cases/{case_id}/analyse")

    review = client.patch(
        f"/api/v1/cases/{case_id}/review",
        json={
            "field_name": "medications",
            "original_value": "Metformin 500 mg daily",
            "reviewed_value": "Metformin 500 mg twice daily",
            "review_status": "corrected",
            "review_comment": "Frequency corrected from medication list.",
        },
    )
    assert review.status_code == 200
    assert review.json()["review_status"] == "corrected"

    audit = client.get(f"/api/v1/cases/{case_id}/audit-events")
    assert audit.status_code == 200
    event_types = [item["event_type"] for item in audit.json()]
    assert "case_created" in event_types
    assert "document_ingested" in event_types
    assert "case_analysed" in event_types
    assert "human_review_saved" in event_types
