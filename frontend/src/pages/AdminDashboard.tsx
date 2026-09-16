import { useEffect, useState } from "react";
import { AlertTriangle, BarChart3, ListChecks, MapPinned } from "lucide-react";
import { api, ApiError } from "../api";
import { useAuth } from "../auth";
import { Analytics } from "../components/Analytics";
import { IncidentDetail } from "../components/IncidentDetail";
import { IncidentMap } from "../components/IncidentMap";
import { IncidentsTable } from "../components/IncidentsTable";
import type { Incident } from "../types";

export function AdminDashboard() {
  const { auth } = useAuth();
  const [incidents, setIncidents] = useState<Incident[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [tab, setTab] = useState<"incidents" | "analytics" | "map">("incidents");

  useEffect(() => {
    let cancelled = false;
    api
      .get<Incident[]>("/api/admin/incidents", auth?.token)
      .then((data) => !cancelled && setIncidents(data))
      .catch((err) => !cancelled && setError(err instanceof ApiError ? err.message : "Failed to load complaints."));
    return () => {
      cancelled = true;
    };
  }, [auth?.token]);

  const selected = incidents?.find((i) => i.id === selectedId) ?? null;
  const duplicateRef = selected?.possible_duplicate_of
    ? incidents?.find((i) => i.id === selected.possible_duplicate_of)?.reference_code
    : undefined;
  const reviewCount = incidents?.filter((i) => i.needs_human_review).length ?? 0;

  return (
    <>
      <div className="page-header">
        <div>
          <div className="eyebrow">Admin</div>
          <h1>All complaints</h1>
          <p>A complete view of every complaint in the system.</p>
        </div>
      </div>

      <div className="shell">
        {error && <div className="error-box">{error}</div>}

        <div className="tabs">
          <button className={tab === "incidents" ? "active" : ""} onClick={() => setTab("incidents")}>
            <ListChecks size={15} /> Complaints
          </button>
          <button className={tab === "analytics" ? "active" : ""} onClick={() => setTab("analytics")}>
            <BarChart3 size={15} /> Analytics
          </button>
          <button className={tab === "map" ? "active" : ""} onClick={() => setTab("map")}>
            <MapPinned size={15} /> Map
          </button>
        </div>

        {incidents && reviewCount > 0 && (
          <div className="review-banner">
            <AlertTriangle size={15} style={{ flexShrink: 0, marginTop: 1 }} />
            <span>{reviewCount} complaint(s) are waiting in the review queue.</span>
          </div>
        )}

        {incidents === null && !error && (
          <div className="loading-row"><span className="spinner" style={{ borderTopColor: "var(--primary)" }} /> Loading complaints…</div>
        )}

        {incidents && tab === "incidents" && (
          <>
            <IncidentsTable incidents={incidents} selectedId={selectedId} onSelect={setSelectedId} />
            {selected && <IncidentDetail incident={selected} duplicateRef={duplicateRef} />}
          </>
        )}

        {incidents && tab === "analytics" && <Analytics incidents={incidents} />}

        {incidents && tab === "map" && <IncidentMap incidents={incidents} />}
      </div>
    </>
  );
}
