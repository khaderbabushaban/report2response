import { Bolt, Droplet, GraduationCap, Home, type LucideIcon, Sandwich, Stethoscope, Trash2, TrafficCone } from "lucide-react";

// Real, approximate coordinates for the Gaza Strip's five governorates - used only
// for the incident map's rough visual placement, not precise geocoding.
export const GOVERNORATE_COORDS: Record<string, [number, number]> = {
  north_gaza: [31.5384, 34.5019],
  gaza: [31.5017, 34.4668],
  deir_al_balah: [31.4181, 34.3517],
  khan_younis: [31.3462, 34.3061],
  rafah: [31.2980, 34.2451],
};

export function governorateCoords(governorateId: string | null): [number, number] | null {
  if (!governorateId) return null;
  return GOVERNORATE_COORDS[governorateId] ?? null;
}

export const CATEGORY_LABELS: Record<string, string> = {
  food: "Food",
  water: "Water",
  electricity: "Electricity",
  health: "Health",
  roads: "Roads",
  shelter: "Shelter",
  telecommunications: "Telecommunications",
  sanitation: "Sanitation",
  education: "Education",
  other: "Other",
};

// Visual identity per domain (category), used for the org/domain cards and icon accents.
// One consistent mapping used everywhere a category needs an icon or color.
export const DOMAIN_VISUALS: Record<string, { icon: LucideIcon; color: string; bg: string }> = {
  food: { icon: Sandwich, color: "#b54708", bg: "#fff8ec" },
  water: { icon: Droplet, color: "#0b5eb0", bg: "#eef6fd" },
  sanitation: { icon: Trash2, color: "#5a6b3f", bg: "#f3f6ec" },
  health: { icon: Stethoscope, color: "#b42318", bg: "#fef3f2" },
  shelter: { icon: Home, color: "#8a4b12", bg: "#fbf1e6" },
  electricity: { icon: Bolt, color: "#a35b00", bg: "#fff6e6" },
  roads: { icon: TrafficCone, color: "#414651", bg: "#f2f4f7" },
  telecommunications: { icon: Bolt, color: "#5925dc", bg: "#f4f0ff" },
  education: { icon: GraduationCap, color: "#175cd3", bg: "#eff4ff" },
  other: { icon: Home, color: "#667085", bg: "#f2f4f7" },
};

export function domainVisual(category: string) {
  return DOMAIN_VISUALS[category] ?? DOMAIN_VISUALS.other;
}
