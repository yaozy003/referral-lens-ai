# ReferralLens

ReferralLens is a production-style prototype for reviewing synthetic clinical referral packages. It helps a hospital admin or clinician inspect uploaded referral documents, generate a structured source-grounded summary, check information completeness with deterministic rules, ask evidence-backed questions, and record human review.

It is not a production healthcare system. It uses synthetic data only, does not provide diagnosis or treatment advice, does not automatically decide patient priority, and all outputs require human confirmation.

## What Problem Does This Solve?

Referral material often arrives as multiple unstructured documents. This prototype shows how an AI workflow can turn those documents into a traceable review surface: key fields, source evidence, missing-information checks, reviewer edits, and an audit trail.

## Why AI Is Appropriate

Language models are useful for extracting ambiguous clinical admin details from unstructured letters and reports. The prototype limits that flexibility by grounding outputs in retrieved chunks, validating evidence after generation, and using deterministic business rules for required-field checks.

## Stack

- Frontend: React, TypeScript, Vite, Material UI
- Backend: FastAPI, Pydantic, SQLAlchemy, PyMuPDF
- Retrieval: local deterministic embeddings with SQLite chunk storage
- AI providers: local demo provider by default, Azure Foundry and AWS Bedrock adapter boundaries
- Evaluation: synthetic cases measuring extraction, citation validity, missing fields, unsupported claims, and abstention

## Quick Start

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e "backend[dev]"
.venv/bin/python scripts/generate_sample_data.py

cd backend
../.venv/bin/uvicorn app.main:app --reload
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). The API docs are at [http://localhost:8000/docs](http://localhost:8000/docs).

Sample PDFs are under `sample-data/case-001` through `sample-data/case-008`.

## Docker

```bash
docker compose up --build
```

Frontend: [http://localhost:5173](http://localhost:5173)  
Backend: [http://localhost:8000](http://localhost:8000)

## Core API

- `POST /api/v1/cases`
- `POST /api/v1/cases/{case_id}/documents`
- `POST /api/v1/cases/{case_id}/analyse`
- `GET /api/v1/cases/{case_id}/analysis`
- `POST /api/v1/cases/{case_id}/questions`
- `PATCH /api/v1/cases/{case_id}/review`
- `GET /api/v1/cases/{case_id}/audit-events`
- `GET /health`

## How Retrieval Works

PDF text is extracted page by page with PyMuPDF. Text is split into page-aware paragraph chunks, embedded with a deterministic local embedding service, and stored with document ID, document name, page number, paragraph index, chunk ID, raw text, and embedding JSON. Retrieval combines vector similarity and keyword overlap.

The default local embedding path keeps the demo runnable without cloud credentials. The architecture is intentionally shaped so the vector store can be replaced by Azure AI Search hybrid retrieval later.

## Grounding And Evidence

Each extracted field includes:

- `value`
- `supported`, `missing`, or `uncertain` status
- evidence with document ID, document name, page, chunk ID, and quote

After extraction, the backend checks that cited chunks exist, page metadata matches, and quotes appear in the source chunk. A supported field with invalid evidence is downgraded to uncertain.

## Deterministic Logic

The language-model/provider layer handles unstructured extraction. Required-field completeness is checked with deterministic Python rules for patient name, date of birth, referring clinician, reason for referral, contact details, relevant investigations, and medication information.

## Insufficient Evidence

Question answering is allowed to abstain. If retrieval does not provide enough support, the API returns:

> The uploaded documents do not contain enough information to answer this question.

## Human Review

The UI allows a reviewer to accept, edit, or mark extracted fields as incorrect. Review records preserve the original AI value, reviewed value, status, reviewer comment, and timestamp. Audit events are recorded for case creation, document ingestion, analysis, question answering, and human review.

## Evaluation

Start the backend, then run:

```bash
.venv/bin/python evaluation/evaluate.py --api-url http://127.0.0.1:8000
```

The evaluation uses a small synthetic dataset and reports:

- Field accuracy
- Medication extraction accuracy
- Citation validity
- Unsupported claim rate
- Missing-field detection
- Abstention accuracy

These results are based on synthetic examples and should not be interpreted as evidence of clinical effectiveness.

## Provider Configuration

Default:

```bash
AI_PROVIDER=local
```

Azure Foundry:

```bash
AI_PROVIDER=azure
AZURE_FOUNDRY_ENDPOINT=
AZURE_FOUNDRY_API_KEY=
AZURE_FOUNDRY_MODEL=
```

AWS Bedrock:

```bash
AI_PROVIDER=bedrock
BEDROCK_MODEL_ID=
AWS_REGION=ap-southeast-2
```

The provider abstraction lets inference move between Microsoft Foundry and Amazon Bedrock without rewriting ingestion, retrieval, evidence validation, review, or evaluation code.

## Limitations Before Real Deployment

Real clinical deployment would require clinical validation, privacy and security review, authentication and role-based access, data retention policies, encryption and key management, model and prompt versioning, bias and safety evaluation, monitoring and incident response, integration with hospital systems, and formal governance approval.
