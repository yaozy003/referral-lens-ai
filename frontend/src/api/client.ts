import type { AnalysisResponse, AnswerResponse, AuditEvent, CaseResponse, DocumentResponse } from "../types/api";

const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

async function parse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed with ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export async function createCase(title: string): Promise<CaseResponse> {
  return parse<CaseResponse>(
    await fetch(`${API_URL}/api/v1/cases`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title }),
    }),
  );
}

export async function listDocuments(caseId: string): Promise<DocumentResponse[]> {
  return parse<DocumentResponse[]>(await fetch(`${API_URL}/api/v1/cases/${caseId}/documents`));
}

export async function uploadDocument(caseId: string, file: File): Promise<DocumentResponse> {
  const form = new FormData();
  form.append("file", file);
  return parse<DocumentResponse>(
    await fetch(`${API_URL}/api/v1/cases/${caseId}/documents`, {
      method: "POST",
      body: form,
    }),
  );
}

export async function analyseCase(caseId: string): Promise<AnalysisResponse> {
  return parse<AnalysisResponse>(await fetch(`${API_URL}/api/v1/cases/${caseId}/analyse`, { method: "POST" }));
}

export async function askQuestion(caseId: string, question: string): Promise<AnswerResponse> {
  return parse<AnswerResponse>(
    await fetch(`${API_URL}/api/v1/cases/${caseId}/questions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    }),
  );
}

export async function saveReview(caseId: string, body: Record<string, unknown>) {
  return parse(
    await fetch(`${API_URL}/api/v1/cases/${caseId}/review`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }),
  );
}

export async function listAuditEvents(caseId: string): Promise<AuditEvent[]> {
  return parse<AuditEvent[]>(await fetch(`${API_URL}/api/v1/cases/${caseId}/audit-events`));
}
