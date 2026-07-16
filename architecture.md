# ReferralLens Architecture

This is a production-style prototype for a narrow referral review workflow using synthetic data only. It does not diagnose, recommend treatment, or decide referral priority.

```mermaid
flowchart LR
    user["Hospital admin or clinician"] --> ui["React + TypeScript review UI"]
    ui --> api["FastAPI REST API"]
    api --> ingest["Document ingestion"]
    ingest --> pdf["PyMuPDF text extraction"]
    pdf --> chunk["Page and paragraph chunking"]
    chunk --> embed["Embedding service"]
    embed --> vector["SQLite-backed vector store"]
    api --> orchestrator["AI orchestrator"]
    orchestrator --> retrieval["Retrieval"]
    retrieval --> vector
    orchestrator --> extraction["Structured extraction"]
    extraction --> provider["Provider abstraction: local, Azure Foundry, Bedrock"]
    orchestrator --> evidence["Evidence validation"]
    orchestrator --> rules["Deterministic completeness rules"]
    orchestrator --> audit["Audit log"]
    api --> review["Human review records"]
    review --> audit
```

## Workflow

1. A user creates a referral case and uploads synthetic PDF documents.
2. The backend extracts text per page, splits text into paragraph chunks, embeds each chunk, and stores chunk metadata with document name, page, and chunk ID.
3. The orchestrator retrieves field-specific chunks and asks the configured provider to return structured field output.
4. The evidence validator confirms that cited chunks exist, page metadata matches, and quoted evidence appears in source text.
5. Deterministic rules check required fields such as patient name, date of birth, referring clinician, reason for referral, contact details, investigations, and medications.
6. The UI displays the structured summary, evidence, completeness checklist, grounded question answering, human review actions, and audit events.

## Provider Strategy

The local provider is deterministic and designed for reliable offline demonstration with the included synthetic cases. The provider boundary supports Azure Foundry or AWS Bedrock without changing API, retrieval, validation, review, or evaluation code.

## Production Gaps

Real clinical deployment would require clinical validation, security and privacy review, authentication, role-based access control, data retention policies, encryption, key management, model and prompt versioning, safety evaluation, monitoring, incident response, hospital system integration, and formal governance approval.
