import { Button, LinearProgress, List, ListItem, ListItemIcon, ListItemText, Stack, Tooltip, Typography } from "@mui/material";
import { CheckCircle2, FileUp, FolderPlus } from "lucide-react";
import type { ChangeEvent } from "react";
import type { DocumentResponse } from "../types/api";

type Props = {
  caseId: string | null;
  documents: DocumentResponse[];
  busy: boolean;
  onCreateCase: () => void;
  onUpload: (files: File[]) => void;
};

export function DocumentUploader({ caseId, documents, busy, onCreateCase, onUpload }: Props) {
  function handleFiles(event: ChangeEvent<HTMLInputElement>) {
    if (event.target.files) {
      onUpload(Array.from(event.target.files));
      event.target.value = "";
    }
  }

  return (
    <Stack spacing={2}>
      <Stack spacing={1}>
        <Typography variant="h2">Documents</Typography>
        <Typography variant="body2" color="text.secondary">
          Synthetic PDFs only. Human review is required before any use.
        </Typography>
      </Stack>
      <Button startIcon={<FolderPlus size={18} />} variant="contained" onClick={onCreateCase} disabled={busy}>
        Create referral case
      </Button>
      <Tooltip title={caseId ? "Upload referral PDFs" : "Create a case before uploading"}>
        <span>
          <Button component="label" startIcon={<FileUp size={18} />} variant="outlined" disabled={!caseId || busy} fullWidth>
            Upload PDFs
            <input hidden multiple accept="application/pdf" type="file" onChange={handleFiles} />
          </Button>
        </span>
      </Tooltip>
      {busy ? <LinearProgress /> : null}
      <List dense disablePadding>
        {documents.map((document) => (
          <ListItem key={document.id} disableGutters>
            <ListItemIcon sx={{ minWidth: 30 }}>
              <CheckCircle2 size={17} color="#0f766e" />
            </ListItemIcon>
            <ListItemText primary={document.filename} secondary={`${document.page_count} page${document.page_count === 1 ? "" : "s"}`} />
          </ListItem>
        ))}
      </List>
    </Stack>
  );
}
