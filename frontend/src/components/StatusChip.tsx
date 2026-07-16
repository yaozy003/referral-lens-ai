import { Chip } from "@mui/material";
import type { EvidenceStatus } from "../types/api";

type Props = {
  status: EvidenceStatus | "complete" | "missing";
};

export function StatusChip({ status }: Props) {
  const label = status.charAt(0).toUpperCase() + status.slice(1);
  const color = status === "supported" || status === "complete" ? "success" : status === "uncertain" ? "warning" : "default";
  return <Chip size="small" label={label} color={color} variant={status === "missing" ? "outlined" : "filled"} />;
}
