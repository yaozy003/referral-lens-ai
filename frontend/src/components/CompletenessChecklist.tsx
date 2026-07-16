import { List, ListItem, ListItemIcon, ListItemText, Stack, Typography } from "@mui/material";
import { CheckCircle2, CircleAlert } from "lucide-react";
import type { CompletenessCheck } from "../types/api";

type Props = {
  checks: CompletenessCheck[];
};

export function CompletenessChecklist({ checks }: Props) {
  return (
    <Stack spacing={1}>
      <Typography variant="h2">Completeness</Typography>
      <List dense disablePadding>
        {checks.map((check) => (
          <ListItem key={check.field} disableGutters alignItems="flex-start">
            <ListItemIcon sx={{ minWidth: 30, mt: 0.5 }}>
              {check.status === "complete" ? <CheckCircle2 size={17} color="#0f766e" /> : <CircleAlert size={17} color="#b45309" />}
            </ListItemIcon>
            <ListItemText
              primary={check.label}
              secondary={check.status === "missing" ? check.detail : null}
              primaryTypographyProps={{ fontWeight: 650, fontSize: 13 }}
            />
          </ListItem>
        ))}
      </List>
    </Stack>
  );
}
