import { Alert, Box, Button, CssBaseline, Divider, Paper, Snackbar, Stack, ThemeProvider, Typography, createTheme } from "@mui/material";
import { Activity, ClipboardCheck } from "lucide-react";
import { useState } from "react";
import { analyseCase, askQuestion, createCase, listAuditEvents, listDocuments, saveReview, uploadDocument } from "../api/client";
import { CompletenessChecklist } from "../components/CompletenessChecklist";
import { DocumentUploader } from "../components/DocumentUploader";
import { EvidencePanel } from "../components/EvidencePanel";
import { QuestionPanel } from "../components/QuestionPanel";
import { ReferralSummary } from "../components/ReferralSummary";
import type { AnalysisResponse, AuditEvent, DocumentResponse, Evidence, ExtractedField } from "../types/api";

const theme = createTheme({
  palette: {
    mode: "light",
    primary: { main: "#0f766e" },
    secondary: { main: "#7c3aed" },
    background: { default: "#f5f7f8", paper: "#ffffff" },
    text: { primary: "#1f2933", secondary: "#5f6b76" },
  },
  shape: { borderRadius: 8 },
  typography: {
    fontFamily: "'Inter', 'Roboto', 'Helvetica', 'Arial', sans-serif",
    h1: { fontSize: 24, fontWeight: 750, letterSpacing: 0 },
    h2: { fontSize: 16, fontWeight: 750, letterSpacing: 0 },
    subtitle2: { fontSize: 13, fontWeight: 750, letterSpacing: 0 },
    button: { textTransform: "none", fontWeight: 700, letterSpacing: 0 },
  },
});

export function CaseReviewPage() {
  const [caseId, setCaseId] = useState<string | null>(null);
  const [documents, setDocuments] = useState<DocumentResponse[]>([]);
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [auditEvents, setAuditEvents] = useState<AuditEvent[]>([]);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [evidenceTitle, setEvidenceTitle] = useState("");
  const [evidence, setEvidence] = useState<Evidence[]>([]);

  async function refreshAudit(id = caseId) {
    if (id) {
      setAuditEvents(await listAuditEvents(id));
    }
  }

  async function handleCreateCase() {
    setBusy(true);
    try {
      const created = await createCase(`Synthetic referral ${new Date().toLocaleString()}`);
      setCaseId(created.id);
      setDocuments([]);
      setAnalysis(null);
      setAuditEvents([]);
      await refreshAudit(created.id);
      setMessage("Referral case created.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unable to create case.");
    } finally {
      setBusy(false);
    }
  }

  async function handleUpload(files: File[]) {
    if (!caseId) return;
    setBusy(true);
    try {
      for (const file of files) {
        await uploadDocument(caseId, file);
      }
      setDocuments(await listDocuments(caseId));
      await refreshAudit(caseId);
      setMessage(`${files.length} document${files.length === 1 ? "" : "s"} uploaded.`);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Upload failed.");
    } finally {
      setBusy(false);
    }
  }

  async function handleAnalyse() {
    if (!caseId) return;
    setBusy(true);
    try {
      setAnalysis(await analyseCase(caseId));
      await refreshAudit(caseId);
      setMessage("Analysis completed with validated evidence.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Analysis failed.");
    } finally {
      setBusy(false);
    }
  }

  function handleEvidence(title: string, field: ExtractedField) {
    setEvidenceTitle(title);
    setEvidence(field.evidence);
  }

  async function handleReview(fieldName: string, originalValue: unknown, reviewedValue: unknown, status: string, comment = "") {
    if (!caseId) return;
    try {
      await saveReview(caseId, {
        field_name: fieldName,
        original_value: originalValue,
        reviewed_value: reviewedValue,
        review_status: status,
        review_comment: comment,
      });
      await refreshAudit(caseId);
      setMessage("Review saved.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Review could not be saved.");
    }
  }

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
        <Box component="header" sx={{ px: { xs: 2, md: 3 }, py: 2, borderBottom: "1px solid #d8dee4", bgcolor: "background.paper" }}>
          <Stack direction={{ xs: "column", md: "row" }} justifyContent="space-between" spacing={1}>
            <Stack direction="row" spacing={1.25} alignItems="center">
              <ClipboardCheck size={24} color="#0f766e" />
              <Box>
                <Typography variant="h1">ReferralLens</Typography>
                <Typography variant="body2" color="text.secondary">
                  Synthetic data only. No diagnosis, treatment advice, automated triage, or production clinical use.
                </Typography>
              </Box>
            </Stack>
            <Stack direction="row" spacing={1} alignItems="center">
              <Typography variant="caption" color="text.secondary">
                {caseId ? `Case ${caseId.slice(0, 8)}` : "No active case"}
              </Typography>
              <Button
                startIcon={<Activity size={16} />}
                variant="contained"
                onClick={handleAnalyse}
                disabled={!caseId || documents.length === 0 || busy}
              >
                Analyse
              </Button>
            </Stack>
          </Stack>
        </Box>

        <Box
          component="main"
          sx={{
            display: "grid",
            gridTemplateColumns: { xs: "1fr", lg: "280px minmax(0, 1fr) 320px" },
            gap: 2,
            p: { xs: 2, md: 3 },
            alignItems: "start",
          }}
        >
          <Paper variant="outlined" sx={{ p: 2 }}>
            <DocumentUploader caseId={caseId} documents={documents} busy={busy} onCreateCase={handleCreateCase} onUpload={handleUpload} />
          </Paper>

          <Stack spacing={2}>
            <Paper variant="outlined" sx={{ p: 2 }}>
              <ReferralSummary analysis={analysis?.analysis ?? null} onEvidence={handleEvidence} onReview={handleReview} />
            </Paper>
            <Paper variant="outlined" sx={{ p: 2 }}>
              <QuestionPanel disabled={!caseId || !analysis} onAsk={(question) => askQuestion(caseId!, question)} />
            </Paper>
          </Stack>

          <Stack spacing={2}>
            <Paper variant="outlined" sx={{ p: 2 }}>
              <CompletenessChecklist checks={analysis?.completeness_checks ?? []} />
            </Paper>
            <Paper variant="outlined" sx={{ p: 2 }}>
              <Stack spacing={1}>
                <Typography variant="h2">Audit Log</Typography>
                <Divider />
                {auditEvents.length === 0 ? (
                  <Typography variant="body2" color="text.secondary">
                    No audit events yet.
                  </Typography>
                ) : (
                  auditEvents.slice(-6).map((event) => (
                    <Box key={event.id}>
                      <Typography variant="subtitle2">{event.event_type.replace(/_/g, " ")}</Typography>
                      <Typography variant="caption" color="text.secondary">
                        {new Date(event.created_at).toLocaleString()}
                      </Typography>
                    </Box>
                  ))
                )}
              </Stack>
            </Paper>
          </Stack>
        </Box>
      </Box>
      <EvidencePanel open={evidenceTitle.length > 0} title={evidenceTitle} evidence={evidence} onClose={() => setEvidenceTitle("")} />
      <Snackbar open={Boolean(message)} autoHideDuration={3500} onClose={() => setMessage(null)}>
        <Alert severity="info" variant="filled" onClose={() => setMessage(null)}>
          {message}
        </Alert>
      </Snackbar>
    </ThemeProvider>
  );
}
