export type Category =
  | "food" | "water" | "electricity" | "health" | "roads"
  | "shelter" | "telecommunications" | "sanitation" | "education" | "other";

export type Severity = "low" | "medium" | "high" | "critical";
export type IncidentStatusValue = "NEW" | "IN_PROGRESS" | "RESOLVED";
export type UserRole = "admin" | "organization";

export interface Incident {
  id: number;
  reference_code: string;
  raw_description: string;
  governorate: string;
  city_or_area: string;
  detailed_address: string | null;
  reported_affected_people: number | null;
  reporter_contact: string | null;
  submitted_at: string;

  category: Category | null;
  severity: Severity | null;
  extracted_affected_people: number | null;
  summary: string | null;
  ai_confidence: number | null;
  needs_human_review: boolean;
  review_reason: string | null;

  organization_id: string | null;
  status: IncidentStatusValue;
  reviewed_by_admin: boolean;

  domain?: string | null;
  agent_used?: string | null;

  image_path?: string | null;
  image_caption?: string | null;
  possible_duplicate_of?: number | null;
  duplicate_similarity?: number | null;
}

export interface Organization {
  id: string;
  name: string;
  category: Category;
  responsibility: string;
  active: boolean;
}

export interface City {
  id: string;
  name: string;
}

export interface Governorate {
  id: string;
  name: string;
  cities: City[];
}

export interface ReportSubmitted {
  reference_code: string;
  id: number;
  message: string;
}

export interface AuthState {
  token: string;
  role: UserRole;
  organization_id: string | null;
}
