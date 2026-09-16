import "leaflet/dist/leaflet.css";
import L from "leaflet";
import { CircleMarker, MapContainer, Popup, TileLayer } from "react-leaflet";
import type { Incident } from "../types";
import { governorateCoords } from "../lib/areas";
import { locationLabel, useLocations } from "../lib/locations";

const SEVERITY_COLOR: Record<string, string> = {
  low: "#027a48",
  medium: "#b54708",
  high: "#d9702b",
  critical: "#b42318",
};

// Ensure default marker icon assets resolve correctly under Vite's bundler.
delete (L.Icon.Default.prototype as unknown as { _getIconUrl?: unknown })._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});

export function IncidentMap({ incidents }: { incidents: Incident[] }) {
  const { governorates } = useLocations();

  // Governorate-level coordinates only (not precise geocoding) - enough to show
  // where reports are concentrated across the Gaza Strip.
  const pinned = incidents
    .map((i) => ({ incident: i, coords: governorateCoords(i.governorate) }))
    .filter((p): p is { incident: Incident; coords: [number, number] } => p.coords !== null);

  const center: [number, number] = pinned.length ? pinned[0].coords : [31.45, 34.4];

  if (pinned.length === 0) {
    return <div className="empty-state">No incidents with a recognized location to plot yet.</div>;
  }

  return (
    <div className="map-wrap">
      <MapContainer center={center} zoom={11} style={{ height: 320, width: "100%" }} scrollWheelZoom={false}>
        <TileLayer
          attribution='&copy; OpenStreetMap contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {pinned.map(({ incident, coords }) => (
          <CircleMarker
            key={incident.id}
            center={coords}
            radius={9}
            pathOptions={{
              color: SEVERITY_COLOR[incident.severity ?? "medium"],
              fillColor: SEVERITY_COLOR[incident.severity ?? "medium"],
              fillOpacity: 0.7,
            }}
          >
            <Popup>
              <strong>#{incident.reference_code}</strong> — {incident.category ?? "unclassified"}
              <br />
              {locationLabel(governorates, incident.governorate, incident.city_or_area)}
              <br />
              Severity: {incident.severity ?? "n/a"}
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
    </div>
  );
}
