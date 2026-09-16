import { useEffect, useState } from "react";
import { api } from "../api";
import type { Governorate } from "../types";

let cache: Governorate[] | null = null;
let inflight: Promise<Governorate[]> | null = null;

async function fetchGovernorates(): Promise<Governorate[]> {
  if (cache) return cache;
  if (!inflight) {
    inflight = api.get<{ governorates: Governorate[] }>("/api/locations").then((res) => {
      cache = res.governorates;
      return cache as Governorate[];
    });
  }
  return inflight;
}

/** Single source of truth for the governorate -> city hierarchy. Every component that
 * needs location dropdowns should use this hook rather than hardcoding a list. */
export function useLocations() {
  const [governorates, setGovernorates] = useState<Governorate[] | null>(cache);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (cache) return;
    fetchGovernorates()
      .then(setGovernorates)
      .catch(() => setError("Could not load the list of governorates. Please try again."));
  }, []);

  return { governorates, error };
}

export function findGovernorate(governorates: Governorate[] | null, id: string) {
  return governorates?.find((g) => g.id === id) ?? null;
}

export function locationLabel(governorates: Governorate[] | null, governorateId?: string | null, cityId?: string | null): string {
  if (!governorateId) return "Unknown location";
  const gov = findGovernorate(governorates, governorateId);
  const govName = gov?.name ?? governorateId;
  if (!cityId) return govName;
  const city = gov?.cities.find((c) => c.id === cityId);
  return `${govName} — ${city?.name ?? cityId}`;
}
