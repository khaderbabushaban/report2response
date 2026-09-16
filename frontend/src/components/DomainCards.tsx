import { useEffect, useState } from "react";
import { motion } from "motion/react";
import { Globe2 } from "lucide-react";
import { api } from "../api";
import { CATEGORY_LABELS, domainVisual } from "../lib/areas";
import { listContainer, listItem } from "../lib/motion";
import type { Organization } from "../types";

export function useActiveOrganizations() {
  const [organizations, setOrganizations] = useState<Organization[] | null>(null);
  useEffect(() => {
    api.get<Organization[]>("/api/organizations").then(setOrganizations).catch(() => setOrganizations([]));
  }, []);
  return organizations;
}

export function WhatCanIReportSection({ organizations }: { organizations: Organization[] | null }) {
  return (
    <section>
      <div className="section-heading"><h2>What can I report?</h2></div>
      <p className="section-intro">
        Every category below is handled by a dedicated organization covering the entire Gaza Strip.
        Describe your situation in your own words — the system figures out where it should go.
      </p>

      {organizations === null && (
        <div className="domain-grid">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="domain-card"><div className="skeleton" style={{ height: 90 }} /></div>
          ))}
        </div>
      )}

      {organizations && (
        <motion.div className="domain-grid" variants={listContainer} initial="initial" animate="animate">
          {organizations.map((org) => {
            const visual = domainVisual(org.category);
            const Icon = visual.icon;
            return (
              <motion.div key={org.id} className="domain-card" variants={listItem} whileHover={{ y: -3 }}>
                <div className="domain-card__icon" style={{ background: visual.bg, color: visual.color }}>
                  <Icon size={20} />
                </div>
                <h3>{CATEGORY_LABELS[org.category] ?? org.category}</h3>
                <p>{org.responsibility}</p>
              </motion.div>
            );
          })}
        </motion.div>
      )}
    </section>
  );
}

export function OrganizationsOverviewSection({ organizations }: { organizations: Organization[] | null }) {
  return (
    <section>
      <div className="section-heading"><h2>Organizations covered by this platform</h2></div>
      <p className="section-intro">
        Each organization is responsible for a specific domain of problems and serves the entire Gaza Strip —
        the incident itself carries the exact location where the problem occurred.
      </p>

      {organizations === null && <div className="loading-row"><span className="spinner" style={{ borderTopColor: "var(--primary)" }} /> Loading organizations…</div>}

      {organizations && (
        <div className="org-overview-list">
          {organizations.map((org) => {
            const visual = domainVisual(org.category);
            const Icon = visual.icon;
            return (
              <div key={org.id} className="org-overview-row">
                <div className="org-overview-row__icon" style={{ background: visual.bg, color: visual.color }}>
                  <Icon size={16} />
                </div>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div className="org-overview-row__name">{org.name}</div>
                  <div className="org-overview-row__desc">{org.responsibility}</div>
                </div>
                <span className="coverage-tag"><Globe2 size={11} /> Gaza Strip</span>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
