import { useState, type FormEvent } from "react";
import { motion } from "motion/react";
import { CheckCircle2, ImagePlus, Send, Users } from "lucide-react";
import { api, ApiError } from "../api";
import { cardEntrance, fadeIn } from "../lib/motion";
import { LocationPicker } from "../components/LocationPicker";
import { OrganizationsOverviewSection, WhatCanIReportSection, useActiveOrganizations } from "../components/DomainCards";
import type { ReportSubmitted } from "../types";

export function ReportPage() {
  const organizations = useActiveOrganizations();

  const [description, setDescription] = useState("");
  const [governorate, setGovernorate] = useState("");
  const [cityOrArea, setCityOrArea] = useState("");
  const [detailedAddress, setDetailedAddress] = useState("");
  const [affectedPeople, setAffectedPeople] = useState("");
  const [reporterContact, setReporterContact] = useState("");
  const [image, setImage] = useState<File | null>(null);

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ReportSubmitted | null>(null);
  const [imageUploadState, setImageUploadState] = useState<"idle" | "uploading" | "done" | "failed">("idle");

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);

    if (description.trim().length < 10) {
      setError("Please describe the problem in a bit more detail (at least 10 characters).");
      return;
    }
    if (!governorate || !cityOrArea) {
      setError("Please select the governorate and city/area where this happened.");
      return;
    }

    setSubmitting(true);
    try {
      const payload: Record<string, unknown> = {
        description: description.trim(),
        governorate,
        city_or_area: cityOrArea,
      };
      if (detailedAddress.trim()) payload.detailed_address = detailedAddress.trim();
      if (affectedPeople.trim()) payload.affected_people = Number(affectedPeople);
      if (reporterContact.trim()) payload.reporter_contact = reporterContact.trim();

      const res = await api.post<ReportSubmitted>("/api/reports", payload);
      setResult(res);

      if (image) {
        setImageUploadState("uploading");
        const form = new FormData();
        form.append("file", image);
        try {
          await api.post(`/api/reports/${res.id}/image`, form);
          setImageUploadState("done");
        } catch {
          setImageUploadState("failed");
        }
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  function reset() {
    setDescription("");
    setGovernorate("");
    setCityOrArea("");
    setDetailedAddress("");
    setAffectedPeople("");
    setReporterContact("");
    setImage(null);
    setResult(null);
    setImageUploadState("idle");
  }

  if (result) {
    return (
      <div className="shell-narrow">
        <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="confirmation-card">
          <motion.div
            className="check-badge"
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ type: "spring", stiffness: 400, damping: 18, delay: 0.05 }}
          >
            <CheckCircle2 size={26} />
          </motion.div>
          <h1 style={{ fontSize: "1.2rem" }}>Complaint submitted</h1>
          <p style={{ color: "var(--text-muted)", fontSize: "0.88rem", margin: "0 0 4px" }}>
            Keep this reference if you'd like to follow up.
          </p>
          <div className="ref-chip">#{result.reference_code}</div>

          {imageUploadState === "uploading" && (
            <div className="hint" style={{ marginTop: 12 }}><span className="spinner" style={{ borderTopColor: "var(--primary)" }} /> Uploading photo…</div>
          )}
          {imageUploadState === "failed" && (
            <div className="hint" style={{ marginTop: 12, color: "var(--red)" }}>
              Photo upload failed, but your complaint was still submitted.
            </div>
          )}

          <p style={{ color: "var(--text-muted)", marginTop: 18, fontSize: "0.84rem", lineHeight: 1.6 }}>
            An AI agent is analyzing your complaint and routing it to the right response team.
            If it needs a human to confirm details, an administrator will review it shortly.
          </p>

          <button className="btn secondary" style={{ marginTop: 16 }} onClick={reset}>
            Submit another complaint
          </button>
        </motion.div>
      </div>
    );
  }

  return (
    <div>
      <div className="hero-band">
        <div className="hero-band__inner">
          <div className="eyebrow">Gaza Strip · Community Reporting</div>
          <h1>Report a problem, reach the right team automatically</h1>
          <p>
            Describe what's happening and where. An AI agent reads your complaint, classifies it,
            and routes it to the organization responsible for that domain — you never need to
            know who to contact.
          </p>
        </div>
      </div>

      <div className="shell" style={{ display: "flex", flexDirection: "column", gap: 40 }}>
        <WhatCanIReportSection organizations={organizations} />

        <section>
          <div className="section-heading"><h2>Submit your complaint</h2></div>
          <p className="section-intro">Fill in the details below. Only the description and location are required.</p>

          {error && (
            <motion.div variants={fadeIn} initial="initial" animate="animate" className="error-box">{error}</motion.div>
          )}

          <motion.form onSubmit={handleSubmit} className="card" variants={cardEntrance} initial="initial" animate="animate" style={{ maxWidth: 640 }}>
            <div className="field">
              <label htmlFor="description">What's happening? <span className="required-mark">*</span></label>
              <textarea
                id="description"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="e.g. We have had no clean drinking water for several days and around 50 households are affected."
                required
              />
            </div>

            <div style={{ marginBottom: 16 }}>
              <LocationPicker
                value={{ governorate, city_or_area: cityOrArea, detailed_address: detailedAddress }}
                onChange={(v) => {
                  setGovernorate(v.governorate);
                  setCityOrArea(v.city_or_area);
                  setDetailedAddress(v.detailed_address);
                }}
              />
            </div>

            <div className="grid-2">
              <div className="field">
                <label htmlFor="affected"><Users size={13} style={{ verticalAlign: -2 }} /> Estimated people affected</label>
                <input
                  id="affected"
                  type="number"
                  min={0}
                  value={affectedPeople}
                  onChange={(e) => setAffectedPeople(e.target.value)}
                  placeholder="Optional"
                />
              </div>
              <div className="field">
                <label htmlFor="contact">Contact info</label>
                <input
                  id="contact"
                  value={reporterContact}
                  onChange={(e) => setReporterContact(e.target.value)}
                  placeholder="Optional — email or phone"
                />
              </div>
            </div>

            <div className="field">
              <label htmlFor="image"><ImagePlus size={13} style={{ verticalAlign: -2 }} /> Supporting photo</label>
              <input
                id="image"
                type="file"
                accept="image/jpeg,image/png,image/webp,image/gif"
                onChange={(e) => setImage(e.target.files?.[0] ?? null)}
              />
              <div className="hint">Optional — helps responders assess the problem faster.</div>
            </div>

            <button className="btn" type="submit" disabled={submitting}>
              {submitting ? <span className="spinner" /> : <Send size={15} />}
              {submitting ? "Submitting…" : "Submit complaint"}
            </button>
          </motion.form>
        </section>

        <OrganizationsOverviewSection organizations={organizations} />
      </div>
    </div>
  );
}
