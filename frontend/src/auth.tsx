import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api } from "./api";
import type { AuthState, UserRole } from "./types";

const STORAGE_KEY = "report2response.auth";

interface AuthContextValue {
  auth: AuthState | null;
  login: (email: string, password: string) => Promise<UserRole>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [auth, setAuth] = useState<AuthState | null>(() => {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? (JSON.parse(raw) as AuthState) : null;
  });

  useEffect(() => {
    if (auth) localStorage.setItem(STORAGE_KEY, JSON.stringify(auth));
    else localStorage.removeItem(STORAGE_KEY);
  }, [auth]);

  async function login(email: string, password: string): Promise<UserRole> {
    const resp = await api.post<{ access_token: string; role: UserRole; organization_id: string | null }>(
      "/api/auth/login",
      { email, password }
    );
    setAuth({ token: resp.access_token, role: resp.role, organization_id: resp.organization_id });
    return resp.role;
  }

  function logout() {
    setAuth(null);
  }

  return <AuthContext.Provider value={{ auth, login, logout }}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
