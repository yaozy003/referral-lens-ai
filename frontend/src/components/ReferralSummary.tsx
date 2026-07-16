import { Box, Button, Divider, Stack, TextField, Tooltip, Typography } from "@mui/material";
import { Check, Edit3, Eye, XCircle } from "lucide-react";
import { useMemo, useState } from "react";
import type { ExtractedField, ReferralAnalysis } from "../types/api";
import { StatusChip } from "./StatusChip";

type FieldRow = {
  key: keyof ReferralAnalysis;
  label: string;
};

const FIELDS: FieldRow[] = [
  { key: "reason_for_referral", label: "Reason for referral" },
  { key: "symptoms", label: "Presenting symptoms" },
  { key: "medical_history", label: "Relevant medical history" },
  { key: "medications", label: "Current medications" },
  { key: "allergies", label: "Allergies" },
  { key: "investigations", label: "Previous investigations" },
  { key: "referring_clinician", label: "Referring clinician" },
  { key: "requested_service", label: "Requested service" },
];

type Props = {
  analysis: ReferralAnalysis | null;
  onEvidence: (title: string, field: ExtractedField) => void;
  onReview: (fieldName: string, originalValue: unknown, reviewedValue: unknown, status: string, comment?: string) => void;
};

function stringifyValue(value: unknown): string {
  if (value === null || value === undefined || value === "") return "Not found in supplied documents";
  if (Array.isArray(value)) return value.length ? value.join("\n") : "Not found in supplied documents";
  return String(value);
}

export function ReferralSummary({ analysis, onEvidence, onReview }: Props) {
  const [editing, setEditing] = useState<keyof ReferralAnalysis | null>(null);
  const [draft, setDraft] = useState("");

  const rows = useMemo(() => {
    if (!analysis) return [];
    return FIELDS.map((field) => ({ ...field, extracted: analysis[field.key] }));
  }, [analysis]);

  if (!analysis) {
    return (
      <Stack spacing={1}>
        <Typography variant="h2">Referral Summary</Typography>
        <Typography color="text.secondary">Upload referral documents and run analysis to populate structured fields.</Typography>
      </Stack>
    );
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h2">Referral Summary</Typography>
      <Stack divider={<Divider flexItem />} spacing={0}>
        {rows.map(({ key, label, extracted }) => {
          const valueText = stringifyValue(extracted.value);
          const isEditing = editing === key;
          return (
            <Box key={key} sx={{ py: 1.5 }}>
              <Stack direction="row" justifyContent="space-between" spacing={2} alignItems="flex-start">
                <Box sx={{ minWidth: 0 }}>
                  <Typography variant="subtitle2">{label}</Typography>
                  {isEditing ? (
                    <TextField
                      value={draft}
                      onChange={(event) => setDraft(event.target.value)}
                      size="small"
                      multiline
                      minRows={2}
                      fullWidth
                      sx={{ mt: 1 }}
                    />
                  ) : (
                    <Typography sx={{ mt: 0.5, whiteSpace: "pre-line", overflowWrap: "anywhere" }}>{valueText}</Typography>
                  )}
                </Box>
                <Stack direction="row" spacing={0.75} alignItems="center" flexShrink={0}>
                  <StatusChip status={extracted.status} />
                  <Tooltip title="View evidence">
                    <Button size="small" variant="outlined" onClick={() => onEvidence(label, extracted)} aria-label={`View evidence for ${label}`}>
                      <Eye size={16} />
                    </Button>
                  </Tooltip>
                </Stack>
              </Stack>
              <Stack direction="row" spacing={1} sx={{ mt: 1 }}>
                {isEditing ? (
                  <>
                    <Button
                      size="small"
                      startIcon={<Check size={15} />}
                      variant="contained"
                      onClick={() => {
                        onReview(key, extracted.value, draft, "corrected", "Reviewed and corrected in prototype UI.");
                        setEditing(null);
                      }}
                    >
                      Save correction
                    </Button>
                    <Button size="small" onClick={() => setEditing(null)}>
                      Cancel
                    </Button>
                  </>
                ) : (
                  <>
                    <Button size="small" startIcon={<Check size={15} />} onClick={() => onReview(key, extracted.value, extracted.value, "accepted")}>
                      Accept
                    </Button>
                    <Button
                      size="small"
                      startIcon={<Edit3 size={15} />}
                      onClick={() => {
                        setEditing(key);
                        setDraft(valueText === "Not found in supplied documents" ? "" : valueText);
                      }}
                    >
                      Edit
                    </Button>
                    <Button
                      size="small"
                      startIcon={<XCircle size={15} />}
                      onClick={() => onReview(key, extracted.value, extracted.value, "incorrect", "Marked incorrect by reviewer.")}
                    >
                      Mark incorrect
                    </Button>
                  </>
                )}
              </Stack>
            </Box>
          );
        })}
      </Stack>
    </Stack>
  );
}
