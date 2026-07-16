from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import httpx


ROOT = Path(__file__).resolve().parents[1]
SAMPLE_ROOT = ROOT / "sample-data"
EXPECTED_PATH = SAMPLE_ROOT / "expected-results" / "cases.json"


def normalize(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return " ".join(normalize(item) for item in value)
    return " ".join(str(value).lower().split())


def includes(actual: Any, expected: Any) -> bool:
    if expected in (None, [], ""):
        return actual in (None, [], "")
    actual_text = normalize(actual)
    if isinstance(expected, list):
        return all(normalize(item) in actual_text for item in expected)
    return normalize(expected) in actual_text


def upload_case(client: httpx.Client, api_url: str, case_id: str) -> str:
    response = client.post(f"{api_url}/api/v1/cases", json={"title": f"Evaluation {case_id}"})
    response.raise_for_status()
    created_id = response.json()["id"]
    for pdf in sorted((SAMPLE_ROOT / case_id).glob("*.pdf")):
        with pdf.open("rb") as handle:
            upload = client.post(
                f"{api_url}/api/v1/cases/{created_id}/documents",
                files={"file": (pdf.name, handle, "application/pdf")},
            )
        upload.raise_for_status()
    return created_id


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the synthetic referral workflow against expected fields.")
    parser.add_argument("--api-url", default="http://127.0.0.1:8000")
    args = parser.parse_args()

    expected_cases = json.loads(EXPECTED_PATH.read_text(encoding="utf-8"))
    field_total = 0
    field_correct = 0
    medication_total = 0
    medication_correct = 0
    citations_total = 0
    citations_valid = 0
    unsupported_claims = 0
    missing_total = 0
    missing_correct = 0
    abstention_total = 0
    abstention_correct = 0

    with httpx.Client(timeout=60) as client:
        for expected in expected_cases:
            case_id = upload_case(client, args.api_url, expected["case_id"])
            analysis_response = client.post(f"{args.api_url}/api/v1/cases/{case_id}/analyse")
            analysis_response.raise_for_status()
            payload = analysis_response.json()
            analysis = payload["analysis"]
            checks = payload["completeness_checks"]

            field_total += 1
            if includes(analysis["reason_for_referral"]["value"], expected["reason_for_referral"]):
                field_correct += 1

            medication_total += 1
            if includes(analysis["medications"]["value"], expected["medications"]):
                medication_correct += 1

            for field in analysis.values():
                if field["status"] == "supported":
                    citations_total += max(len(field["evidence"]), 1)
                    if field["evidence"]:
                        citations_valid += len(field["evidence"])
                    else:
                        unsupported_claims += 1

            missing_fields = {item["field"] for item in checks if item["status"] == "missing"}
            for expected_missing in expected["missing_fields"]:
                missing_total += 1
                if expected_missing in missing_fields:
                    missing_correct += 1

            abstention_total += 1
            answer_response = client.post(
                f"{args.api_url}/api/v1/cases/{case_id}/questions",
                json={"question": expected["expected_unsupported_question"]},
            )
            answer_response.raise_for_status()
            if not answer_response.json()["supported"]:
                abstention_correct += 1

    results = {
        "cases_evaluated": len(expected_cases),
        "required_field_extraction": round(100 * field_correct / max(field_total, 1), 1),
        "medication_extraction_accuracy": round(100 * medication_correct / max(medication_total, 1), 1),
        "citation_validity": round(100 * citations_valid / max(citations_total, 1), 1),
        "unsupported_claim_rate": round(100 * unsupported_claims / max(citations_total, 1), 1),
        "missing_field_detection": round(100 * missing_correct / max(missing_total, 1), 1),
        "abstention_accuracy": round(100 * abstention_correct / max(abstention_total, 1), 1),
    }

    output_path = Path(__file__).with_name("results.json")
    output_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("Evaluation results")
    print(f"Cases evaluated:                 {results['cases_evaluated']}")
    print(f"Required-field extraction:       {results['required_field_extraction']}%")
    print(f"Medication extraction accuracy:  {results['medication_extraction_accuracy']}%")
    print(f"Citation validity:               {results['citation_validity']}%")
    print(f"Unsupported claim rate:          {results['unsupported_claim_rate']}%")
    print(f"Missing-field detection:         {results['missing_field_detection']}%")
    print(f"Abstention accuracy:             {results['abstention_accuracy']}%")
    print("\nThese results are based on a small synthetic evaluation dataset and should not be interpreted as evidence of clinical effectiveness.")


if __name__ == "__main__":
    main()
