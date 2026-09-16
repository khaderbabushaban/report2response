import { MapPin } from "lucide-react";
import { findGovernorate, useLocations } from "../lib/locations";

interface LocationValue {
  governorate: string;
  city_or_area: string;
  detailed_address: string;
}

export function LocationPicker({
  value,
  onChange,
}: {
  value: LocationValue;
  onChange: (value: LocationValue) => void;
}) {
  const { governorates, error } = useLocations();
  const selectedGovernorate = findGovernorate(governorates, value.governorate);

  function handleGovernorateChange(governorate: string) {
    onChange({ ...value, governorate, city_or_area: "" });
  }

  return (
    <div className="location-section">
      <div className="location-section__header">
        <MapPin size={16} style={{ color: "var(--primary)" }} />
        Incident Location
      </div>
      <p className="location-section__hint">
        Select the area where the incident occurred. You can then provide a more detailed address or nearby landmark.
      </p>

      {error && <div className="error-box">{error}</div>}

      <div className="grid-2">
        <div className="field">
          <label htmlFor="governorate">Governorate <span className="required-mark">*</span></label>
          <select
            id="governorate"
            value={value.governorate}
            onChange={(e) => handleGovernorateChange(e.target.value)}
            required
            disabled={!governorates}
          >
            <option value="">{governorates ? "Select governorate…" : "Loading…"}</option>
            {governorates?.map((g) => (
              <option key={g.id} value={g.id}>{g.name}</option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="city">City / Area <span className="required-mark">*</span></label>
          <select
            id="city"
            value={value.city_or_area}
            onChange={(e) => onChange({ ...value, city_or_area: e.target.value })}
            required
            disabled={!selectedGovernorate}
          >
            <option value="">{selectedGovernorate ? "Select city / area…" : "Select a governorate first"}</option>
            {selectedGovernorate?.cities.map((c) => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="field" style={{ marginBottom: 0 }}>
        <label htmlFor="detailed_address">Detailed Address</label>
        <input
          id="detailed_address"
          value={value.detailed_address}
          onChange={(e) => onChange({ ...value, detailed_address: e.target.value })}
          placeholder="e.g. Near Al-Shifa Hospital, beside the main market, building 12"
        />
        <div className="hint">Optional — a landmark or exact address helps responders find the location faster.</div>
      </div>
    </div>
  );
}
