import { motion } from "motion/react";
import { Inbox } from "lucide-react";
import type { Incident } from "../types";
import { CATEGORY_LABELS } from "../lib/areas";
import { locationLabel, useLocations } from "../lib/locations";
import { listContainer, listItem } from "../lib/motion";
import { SeverityPill, StatusPill } from "./Pills";

export function IncidentsTable({
  incidents,
  selectedId,
  onSelect,
}: {
  incidents: Incident[];
  selectedId: number | null;
  onSelect: (id: number) => void;
}) {
  const { governorates } = useLocations();

  if (incidents.length === 0) {
    return (
      <div className="empty-state">
        <div className="empty-icon"><Inbox size={28} /></div>
        No complaints here yet.
      </div>
    );
  }

  return (
    <table className="incidents">
      <thead>
        <tr>
          <th>Ref</th>
          <th>Category</th>
          <th>Severity</th>
          <th>Location</th>
          <th>Status</th>
          <th>Submitted</th>
        </tr>
      </thead>
      <motion.tbody variants={listContainer} initial="initial" animate="animate">
        {incidents.map((i) => (
          <motion.tr
            key={i.id}
            variants={listItem}
            className="clickable"
            onClick={() => onSelect(i.id)}
            style={selectedId === i.id ? { background: "var(--primary-surface)" } : undefined}
          >
            <td className="ref-code">#{i.reference_code}</td>
            <td>{i.category ? CATEGORY_LABELS[i.category] : "—"}</td>
            <td><SeverityPill severity={i.severity} /></td>
            <td>{locationLabel(governorates, i.governorate, i.city_or_area)}</td>
            <td><StatusPill status={i.status} /></td>
            <td style={{ color: "var(--text-muted)" }}>{new Date(i.submitted_at).toLocaleString()}</td>
          </motion.tr>
        ))}
      </motion.tbody>
    </table>
  );
}
