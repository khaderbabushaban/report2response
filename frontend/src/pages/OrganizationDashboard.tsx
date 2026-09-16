import { useEffect, useState } from "react";
import { CheckCircle2, Inbox, ListTodo } from "lucide-react";
import { api, ApiError } from "../api";
import { useAuth } from "../auth";
import { AnimatedNumber } from "../components/AnimatedNumber";
import { IncidentDetail } from "../components/IncidentDetail";
import { IncidentsTable } from "../components/IncidentsTable";
import type { Incident, IncidentStatusValue } from "../types";

const STATUS_FILTERS: Array<IncidentStatusValue | "ALL"> = ["ALL", "NEW", "IN_PROGRESS", "RESOLVED"];
const NEXT_STATUS: Record<IncidentStatusValue, IncidentStatusValue | null> = {
  NEW: "IN_PROGRESS",
  IN_PROGRESS: "RESOLVED",
  RESOLVED: null,
};

export function OrganizationDashboard() {
  const { auth } = useAuth();
  const [incidents, setIncidents] = useState<Incident[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [filter, setFilter] = useState<IncidentStatusValue | "ALL">("ALL");
  const [updating, setUpdating] = useState(false);

  function reload() {
    api
      .get<Incident[]>("/api/organization/incidents", auth?.token)
      .then(setIncidents)
      .catch((err) => setError(err instanceof ApiError ? err.message : "Failed to load complaints."));
  }

  useEffect(reload, [auth?.token]);

  const filtered = incidents?.filter((i) => filter === "ALL" || i.status === filter) ?? [];
  const selected = incidents?.find((i) => i.id === selectedId) ?? null;
  const duplicateRef = selected?.possible_duplicate_of
    ? incidents?.find((i) => i.id === selected.possible_duplicate_of)?.reference_code
    : undefined;

  async function advanceStatus() {
    if (!selected) return;
    const next = NEXT_STATUS[selected.status];
    if (!next) return;
    setUpdating(true);
    try {
      const updated = await api.patch<Incident>(
        `/api/organization/incidents/${selected.id}/status`,
        { status: next },
        auth?.token
      );
      setIncidents((prev) => prev?.map((i) => (i.id === updated.id ? updated : i)) ?? prev);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to update status.");
    } finally {
      setUpdating(false);
    }
  }

  const stats = {
    total: incidents?.length ?? 0,
    open: incidents?.filter((i) => i.status !== "RESOLVED").length ?? 0,
    resolved: incidents?.filter((i) => i.status === "RESOLVED").length ?? 0,
  };

  return (
    <>
      <div className="page-header">
        <div>
          <div className="eyebrow">Organization dashboard</div>
          <h1>My complaints</h1>
          <p>Complaints routed to your organization, and their current status.</p>
        </div>
      </div>

      <div className="shell">
        {error && <div className="error-box">{error}</div>}

        {incidents && (
          <div className="grid-3" style={{ marginBottom: 20 }}>
            <div className="stat-card">
              <div className="stat-card__top"><div className="stat-icon"><Inbox size={16} /></div></div>
              <div className="stat-value"><AnimatedNumber value={stats.total} /></div>
              <div className="stat-label">Assigned</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__top"><div className="stat-icon" style={{ color: "var(--amber)" }}><ListTodo size={16} /></div></div>
              <div className="stat-value"><AnimatedNumber value={stats.open} /></div>
              <div className="stat-label">Open</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__top"><div className="stat-icon" style={{ color: "var(--green)" }}><CheckCircle2 size={16} /></div></div>
              <div className="stat-value"><AnimatedNumber value={stats.resolved} /></div>
              <div className="stat-label">Resolved</div>
            </div>
          </div>
        )}

        <div className="tabs">
          {STATUS_FILTERS.map((s) => (
            <button key={s} className={filter === s ? "active" : ""} onClick={() => setFilter(s)}>
              {s === "ALL" ? "All" : s.replace("_", " ")}
            </button>
          ))}
        </div>

        {incidents === null && !error && <div className="loading-row"><span className="spinner" style={{ borderTopColor: "var(--primary)" }} /> Loading…</div>}

        {incidents && <IncidentsTable incidents={filtered} selectedId={selectedId} onSelect={setSelectedId} />}

        {selected && (
          <IncidentDetail
            incident={selected}
            duplicateRef={duplicateRef}
            actions={
              NEXT_STATUS[selected.status] ? (
                <button className="btn" onClick={advanceStatus} disabled={updating}>
                  {updating && <span className="spinner" />}
                  Mark as {NEXT_STATUS[selected.status]?.replace("_", " ")}
                </button>
              ) : (
                <span className="hint">This complaint is resolved.</span>
              )
            }
          />
        )}
      </div>
    </>
  );
}
