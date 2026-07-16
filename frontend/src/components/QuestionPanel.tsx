import { Box, Button, Divider, Stack, TextField, Typography } from "@mui/material";
import { SendHorizonal } from "lucide-react";
import { useState } from "react";
import type { AnswerResponse } from "../types/api";
import { StatusChip } from "./StatusChip";

type Props = {
  disabled: boolean;
  onAsk: (question: string) => Promise<AnswerResponse>;
};

export function QuestionPanel({ disabled, onAsk }: Props) {
  const [question, setQuestion] = useState("What investigations have already been completed?");
  const [answer, setAnswer] = useState<AnswerResponse | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit() {
    if (!question.trim()) return;
    setBusy(true);
    try {
      setAnswer(await onAsk(question.trim()));
    } finally {
      setBusy(false);
    }
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h2">Ask About This Referral</Typography>
      <Stack direction={{ xs: "column", sm: "row" }} spacing={1}>
        <TextField
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          disabled={disabled || busy}
          size="small"
          fullWidth
          label="Question"
        />
        <Button startIcon={<SendHorizonal size={17} />} variant="contained" disabled={disabled || busy} onClick={submit}>
          Ask
        </Button>
      </Stack>
      {answer ? (
        <Box>
          <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
            <Typography variant="subtitle2">Answer</Typography>
            <StatusChip status={answer.supported ? "supported" : "missing"} />
          </Stack>
          <Typography>{answer.answer}</Typography>
          {answer.evidence.length ? (
            <>
              <Divider sx={{ my: 1.5 }} />
              <Stack spacing={0.5}>
                {answer.evidence.map((item) => (
                  <Typography key={`${item.chunk_id}-${item.page}`} variant="caption" color="text.secondary">
                    Source: {item.document_name}, page {item.page}
                  </Typography>
                ))}
              </Stack>
            </>
          ) : null}
        </Box>
      ) : null}
    </Stack>
  );
}
