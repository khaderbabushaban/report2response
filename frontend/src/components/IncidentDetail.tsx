import type { ReactNode } from "react";
import { motion } from "motion/react";
import { AlertTriangle, Copy, MapPin } from "lucide-react";
import { imageUrl } from "../api";
import type { Incident } from "../types";
import { CATEGORY_LABELS } from "../lib/areas";
import { cardEntrance } from "../lib/motion";
import { locationLabel, useLocations } from "../lib/locations";
import { SeverityPill, StatusPill } from "./Pills";

export function IncidentDetail({
  incident,
  actions,
  duplicateRef,
}: {
  incident: Incident;
  actions?: ReactNode;
  duplicateRef?: string;
}) {
  const img = imageUrl(incident.image_path);
  const { governorates } = useLocations();

  return (
    <motion.div className="card" style={{ marginTop: 14 }} variants={cardEntrance} initial="initial" animate="animate">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 12 }}>
        <div>
          <div className="eyebrow">#{incident.reference_code}</div>
          <h2 style={{ margin: 0 }}>
            {incident.category ? CATEGORY_LABELS[incident.category] : "Unclassified"} complaint
          </h2>
        </div>
        <StatusPill status={incident.status} />
      </div>

      {incident.needs_human_review && (
        <div className="review-banner">
          <AlertTriangle size={15} style={{ flexShrink: 0, marginTop: 1 }} />
          <span>Needs human review{incident.review_reason ? `: ${incident.review_reason}` : "."}</span>
        </div>
      )}

      {incident.possible_duplicate_of && (
        <div className="duplicate-banner">
          <Copy size={15} style={{ flexShrink: 0, marginTop: 1 }} />
          <span>
            Possible duplicate of complaint #{duplicateRef ?? incident.possible_duplicate_of}
            {incident.duplicate_similarity != null && ` (${Math.round(incident.duplicate_similarity * 100)}% similar text)`}.
          </span>
        </div>
      )}

      <div className="grid-2" style={{ marginTop: 18 }}>
        <div>
          <div className="section-label">Original complaint</div>
          <p style={{ fontSize: "0.87rem", lineHeight: 1.6, color: "var(--text-secondary)" }}>{incident.raw_description}</p>

          <div className="location-readout">
            <MapPin size={13} style={{ color: "var(--primary)" }} />
            {locationLabel(governorates, incident.governorate, incident.city_or_area)}
          </div>
          {incident.detailed_address && (
            <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", marginTop: 3, paddingLeft: 19 }}>
              {incident.detailed_address}
            </div>
          )}

          {incident.reporter_contact && (
            <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", marginTop: 8 }}>
              Reporter contact: {incident.reporter_contact}
            </div>
          )}
          {img && (
            <img
              src={img}
              alt="Attached to complaint"
              style={{ maxWidth: "100%", borderRadius: "var(--radius-sm)", border: "1px solid var(--border)", marginTop: 10 }}
            />
          )}
          {incident.image_caption && (
            <div className="hint" style={{ marginTop: 6 }}>Image note: {incident.image_caption}</div>
          )}
        </div>

        <div>
          <div className="section-label">AI analysis</div>
          {incident.agent_used && (
            <div className="meta-row"><span>Handled by</span><span>{incident.agent_used}</span></div>
          )}
          <div className="meta-row"><span>Severity</span><span><SeverityPill severity={incident.severity} /></span></div>
          <div className="meta-row"><span>Affected people</span><span>{incident.extracted_affected_people ?? incident.reported_affected_people ?? "unknown"}</span></div>
          <div className="meta-row"><span>Confidence</span><span>{incident.ai_confidence != null ? `${Math.round(incident.ai_confidence * 100)}%` : "—"}</span></div>
          {incident.ai_confidence != null && (
            <div className="confidence-bar">
              <motion.div
                className="confidence-bar__fill"
                initial={{ width: 0 }}
                animate={{ width: `${Math.round(incident.ai_confidence * 100)}%` }}
                transition={{ duration: 0.5, ease: "easeOut" }}
              />
            </div>
          )}
          {incident.summary && <p className="hint" style={{ marginTop: 12, lineHeight: 1.5 }}>{incident.summary}</p>}
        </div>
      </div>

      {actions && <div style={{ marginTop: 18, borderTop: "1px solid var(--border)", paddingTop: 16 }}>{actions}</div>}
    </motion.div>
  );
}
