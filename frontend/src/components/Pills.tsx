import type { IncidentStatusValue, Severity } from "../types";

export function SeverityPill({ severity }: { severity: Severity | null }) {
  if (!severity) return <span className="severity-pill" style={{ color: "var(--text-faint)" }}>unclassified</span>;
  return (
    <span className={`severity-pill severity-${severity}`}>
      <span className="severity-dot" />
      {severity}
    </span>
  );
}

const STATUS_LABELS: Record<IncidentStatusValue, string> = {
  NEW: "New",
  IN_PROGRESS: "In progress",
  RESOLVED: "Resolved",
};

export function StatusPill({ status }: { status: IncidentStatusValue }) {
  const cls = status.toLowerCase();
  return <span className={`status-pill ${cls}`}>{STATUS_LABELS[status]}</span>;
}
