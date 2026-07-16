import { Box, Divider, Drawer, Stack, Typography } from "@mui/material";
import type { Evidence } from "../types/api";

type Props = {
  open: boolean;
  title: string;
  evidence: Evidence[];
  onClose: () => void;
};

export function EvidencePanel({ open, title, evidence, onClose }: Props) {
  return (
    <Drawer anchor="right" open={open} onClose={onClose} PaperProps={{ sx: { width: { xs: "100%", sm: 440 }, p: 3 } }}>
      <Stack spacing={2}>
        <Typography variant="h2">{title}</Typography>
        {evidence.length === 0 ? (
          <Typography color="text.secondary">No validated evidence is available for this field.</Typography>
        ) : (
          evidence.map((item) => (
            <Box key={`${item.chunk_id}-${item.quote}`}>
              <Typography variant="subtitle2">
                {item.document_name}, page {item.page}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                Chunk {item.chunk_id}
              </Typography>
              <Typography sx={{ mt: 1, lineHeight: 1.6 }}>"{item.quote}"</Typography>
              <Divider sx={{ mt: 2 }} />
            </Box>
          ))
        )}
      </Stack>
    </Drawer>
  );
}
