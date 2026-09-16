import { useEffect, useState } from "react";
import { motion } from "motion/react";
import { CheckCircle2 } from "lucide-react";
import { api, ApiError } from "../api";
import { useAuth } from "../auth";
import { IncidentDetail } from "../components/IncidentDetail";
import { fadeIn, listContainer, listItem } from "../lib/motion";
import type { Category, Incident, Organization, Severity } from "../types";
import { CATEGORY_LABELS } from "../lib/areas";

const CATEGORIES: Category[] = [
  "food", "water", "electricity", "health", "roads", "shelter", "telecommunications", "sanitation", "education", "other",
];
const SEVERITIES: Severity[] = ["low", "medium", "high", "critical"];

function ReviewForm({
  incident,
  organizations,
  onApproved,
}: {
  incident: Incident;
  organizations: Organization[];
  onApproved: (updated: Incident) => void;
}) {
  const { auth } = useAuth();
  const [category, setCategory] = useState<Category>(incident.category ?? "other");
  const [severity, setSeverity] = useState<Severity>(incident.severity ?? "medium");
  const [affected, setAffected] = useState(
    String(incident.extracted_affected_people ?? incident.reported_affected_people ?? "")
  );
  const [orgId, setOrgId] = useState(incident.organization_id ?? "");
  const [notes, setNotes] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const relevantOrgs = organizations.filter((o) => o.active);

  async function handleApprove() {
    setError(null);
    if (!orgId) {
      setError("Please select an organization before approving.");
      return;
    }
    setSaving(true);
    try {
      const updated = await api.patch<Incident>(
        `/api/admin/incidents/${incident.id}/review`,
        {
          category,
          severity,
          extracted_affected_people: affected ? Number(affected) : null,
          organization_id: orgId,
          admin_notes: notes || null,
        },
        auth?.token
      );
      onApproved(updated);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to approve and assign.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div>
      <div className="section-label">Admin correction</div>
      {error && <div className="error-box">{error}</div>}

      <div className="grid-2">
        <div className="field">
          <label>Category</label>
          <select value={category} onChange={(e) => setCategory(e.target.value as Category)}>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>{CATEGORY_LABELS[c]}</option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Severity</label>
          <select value={severity} onChange={(e) => setSeverity(e.target.value as Severity)}>
            {SEVERITIES.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Affected people</label>
          <input type="number" min={0} value={affected} onChange={(e) => setAffected(e.target.value)} />
        </div>
      </div>

      <div className="field">
        <label>Organization <span className="required-mark">*</span></label>
        <select value={orgId} onChange={(e) => setOrgId(e.target.value)}>
          <option value="">Select an organization…</option>
          {relevantOrgs.map((o) => (
            <option key={o.id} value={o.id}>{o.name} ({CATEGORY_LABELS[o.category]})</option>
          ))}
        </select>
      </div>

      <div className="field">
        <label>Admin notes</label>
        <textarea value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Optional context for the record" />
      </div>

      <button className="btn" onClick={handleApprove} disabled={saving}>
        {saving ? <span className="spinner" /> : <CheckCircle2 size={15} />}
        {saving ? "Approving…" : "Approve & Assign"}
      </button>
    </div>
  );
}

export function AdminReview() {
  const { auth } = useAuth();
  const [queue, setQueue] = useState<Incident[] | null>(null);
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [expandedId, setExpandedId] = useState<number | null>(null);
  const [justApproved, setJustApproved] = useState<number | null>(null);

  function reload() {
    Promise.all([
      api.get<Incident[]>("/api/admin/review", auth?.token),
      api.get<Organization[]>("/api/admin/organizations", auth?.token),
    ])
      .then(([inc, orgs]) => {
        setQueue(inc);
        setOrganizations(orgs);
      })
      .catch((err) => setError(err instanceof ApiError ? err.message : "Failed to load the review queue."));
  }

  useEffect(reload, [auth?.token]);

  function handleApproved(updated: Incident) {
    setQueue((prev) => (prev ? prev.filter((i) => i.id !== updated.id) : prev));
    setJustApproved(updated.id);
    setExpandedId(null);
  }

  return (
    <>
      <div className="page-header">
        <div>
          <div className="eyebrow">Admin</div>
          <h1>Review queue</h1>
          <p>These complaints need a human to confirm details before routing — the AI wasn't confident enough to auto-route them.</p>
        </div>
      </div>

      <div className="shell">
        {error && <div className="error-box">{error}</div>}
        {justApproved && (
          <motion.div variants={fadeIn} initial="initial" animate="animate" className="success-box">
            Complaint #{justApproved} was approved and assigned to the organization.
          </motion.div>
        )}

        {queue === null && !error && <div className="loading-row"><span className="spinner" style={{ borderTopColor: "var(--primary)" }} /> Loading…</div>}

        {queue && queue.length === 0 && (
          <div className="empty-state">Nothing needs review right now.</div>
        )}

        <motion.div variants={listContainer} initial="initial" animate="animate">
          {queue?.map((incident) => (
            <motion.div key={incident.id} variants={listItem}>
              <IncidentDetail
                incident={incident}
                actions={
                  expandedId === incident.id ? (
                    <ReviewForm incident={incident} organizations={organizations} onApproved={handleApproved} />
                  ) : (
                    <button className="btn secondary small" onClick={() => setExpandedId(incident.id)}>
                      Review this complaint
                    </button>
                  )
                }
              />
            </motion.div>
          ))}
        </motion.div>
      </div>
    </>
  );
}
