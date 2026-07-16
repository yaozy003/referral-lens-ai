# Demo Script And Resume Notes

## Two-Minute Demo

1. Open the React app and state the scope: synthetic referral review only, no diagnosis, no treatment advice, no automated triage.
2. Create a referral case.
3. Upload `sample-data/case-001/gp-referral.pdf`, `medication-list.pdf`, and `pathology-report.pdf`.
4. Click Analyse.
5. Show the structured referral summary and the `supported`, `missing`, or `uncertain` status per field.
6. Open evidence for reason for referral and show the document, page, chunk ID, and quote.
7. Show the deterministic completeness checklist.
8. Ask: `What investigations have already been completed?`
9. Ask: `What is the recommended treatment plan?` and show abstention.
10. Edit or mark one field and save review.
11. Show audit events.
12. Open `evaluation/results.json` or rerun `evaluation/evaluate.py`.
13. Open `architecture.md`.

Closing line:

> The purpose of this prototype is not to automate clinical decision-making. It demonstrates how AI reasoning, deterministic validation, evidence retrieval and human review can be combined into an auditable operational workflow.

## Resume Bullets

ReferralLens - Personal AI Engineering Project

- Designed and implemented a production-style AI workflow using Python, FastAPI, React and retrieval-augmented generation to process synthetic clinical referral documents.
- Built orchestration combining structured extraction, vector retrieval, deterministic completeness checks and post-generation evidence validation.
- Implemented source-grounded question answering with document- and page-level citations, explicit abstention when evidence was insufficient, and a human review workflow.
- Created a synthetic evaluation suite measuring field extraction accuracy, citation validity, missing-information detection, abstention accuracy and unsupported claim rate.
- Containerised the application with Docker files and documented security, privacy, monitoring and clinical-governance requirements for a potential production implementation.
