import { AlertTriangle, CheckCircle2, Layers } from "lucide-react";
import type { Incident } from "../types";
import { CATEGORY_LABELS } from "../lib/areas";
import { AnimatedNumber } from "./AnimatedNumber";

function countBy(items: Incident[], key: (i: Incident) => string | null): Record<string, number> {
  const counts: Record<string, number> = {};
  for (const item of items) {
    const k = key(item) ?? "unclassified";
    counts[k] = (counts[k] ?? 0) + 1;
  }
  return counts;
}

function BarRow({ label, count, max, color }: { label: string; count: number; max: number; color: string }) {
  const pct = max === 0 ? 0 : Math.round((count / max) * 100);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 9 }}>
      <div style={{ width: 130, fontSize: "0.8rem", flexShrink: 0, color: "var(--text-secondary)" }}>{label}</div>
      <div style={{ flex: 1, background: "var(--gray-surface)", borderRadius: 3, height: 8, overflow: "hidden" }}>
        <div style={{ width: `${pct}%`, background: color, height: "100%", transition: "width 0.4s ease" }} />
      </div>
      <div style={{ width: 22, fontSize: "0.78rem", textAlign: "right", flexShrink: 0, color: "var(--text-muted)" }}>{count}</div>
    </div>
  );
}

export function Analytics({ incidents }: { incidents: Incident[] }) {
  const total = incidents.length;
  const needsReview = incidents.filter((i) => i.needs_human_review).length;
  const resolved = incidents.filter((i) => i.status === "RESOLVED").length;

  const byCategory = countBy(incidents, (i) => i.category);
  const bySeverity = countBy(incidents, (i) => i.severity);
  const maxCategory = Math.max(1, ...Object.values(byCategory));
  const maxSeverity = Math.max(1, ...Object.values(bySeverity));

  const severityColor: Record<string, string> = {
    low: "#027a48", medium: "#b54708", high: "#d9702b", critical: "#b42318", unclassified: "#98a2b3",
  };

  return (
    <div>
      <div className="grid-3" style={{ marginBottom: 24 }}>
        <div className="stat-card">
          <div className="stat-card__top"><div className="stat-icon"><Layers size={16} /></div></div>
          <div className="stat-value"><AnimatedNumber value={total} /></div>
          <div className="stat-label">Total complaints</div>
        </div>
        <div className="stat-card">
          <div className="stat-card__top"><div className="stat-icon" style={{ color: "var(--amber)" }}><AlertTriangle size={16} /></div></div>
          <div className="stat-value"><AnimatedNumber value={needsReview} /></div>
          <div className="stat-label">Needing review</div>
        </div>
        <div className="stat-card">
          <div className="stat-card__top"><div className="stat-icon" style={{ color: "var(--green)" }}><CheckCircle2 size={16} /></div></div>
          <div className="stat-value"><AnimatedNumber value={resolved} /></div>
          <div className="stat-label">Resolved</div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="section-label">By category</div>
          {Object.entries(byCategory).map(([cat, count]) => (
            <BarRow key={cat} label={CATEGORY_LABELS[cat] ?? cat} count={count} max={maxCategory} color="var(--primary)" />
          ))}
        </div>
        <div className="card">
          <div className="section-label">By severity</div>
          {Object.entries(bySeverity).map(([sev, count]) => (
            <BarRow key={sev} label={sev} count={count} max={maxSeverity} color={severityColor[sev] ?? "var(--primary)"} />
          ))}
        </div>
      </div>
    </div>
  );
}
