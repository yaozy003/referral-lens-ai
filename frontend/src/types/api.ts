export type EvidenceStatus = "supported" | "missing" | "uncertain";

export type Evidence = {
  document_id: string;
  document_name: string;
  page: number;
  chunk_id: string;
  quote: string;
};

export type ExtractedField<T = unknown> = {
  value: T | null;
  status: EvidenceStatus;
  evidence: Evidence[];
};

export type ReferralAnalysis = {
  patient_name: ExtractedField<string>;
  date_of_birth: ExtractedField<string>;
  patient_contact: ExtractedField<string>;
  reason_for_referral: ExtractedField<string>;
  symptoms: ExtractedField<string>;
  medical_history: ExtractedField<string>;
  medications: ExtractedField<string[]>;
  allergies: ExtractedField<string>;
  investigations: ExtractedField<string>;
  referring_clinician: ExtractedField<string>;
  requested_service: ExtractedField<string>;
};

export type CompletenessCheck = {
  field: string;
  label: string;
  status: "complete" | "missing";
  detail?: string | null;
};

export type CaseResponse = {
  id: string;
  title: string;
  created_at: string;
};

export type DocumentResponse = {
  id: string;
  case_id: string;
  filename: string;
  content_type: string;
  page_count: number;
  chunks_created: number;
};

export type AnalysisResponse = {
  id: string;
  case_id: string;
  model_name: string;
  analysis: ReferralAnalysis;
  completeness_checks: CompletenessCheck[];
  created_at: string;
};

export type AnswerResponse = {
  answer: string;
  supported: boolean;
  evidence: Evidence[];
};

export type AuditEvent = {
  id: string;
  case_id: string | null;
  event_type: string;
  payload: Record<string, unknown>;
  created_at: string;
};
