import { Navigate, Route, BrowserRouter, Routes } from "react-router-dom";
import { AuthProvider } from "./auth";
import { AppShell } from "./components/AppShell";
import { PublicLayout } from "./components/PublicLayout";
import { RequireRole } from "./components/RequireRole";
import { AdminDashboard } from "./pages/AdminDashboard";
import { AdminReview } from "./pages/AdminReview";
import { LoginPage } from "./pages/LoginPage";
import { OrganizationDashboard } from "./pages/OrganizationDashboard";
import { ReportPage } from "./pages/ReportPage";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<PublicLayout />}>
            <Route path="/" element={<Navigate to="/report" replace />} />
            <Route path="/report" element={<ReportPage />} />
            <Route path="/login" element={<LoginPage />} />
          </Route>

          <Route element={<AppShell />}>
            <Route
              path="/admin/dashboard"
              element={
                <RequireRole role="admin">
                  <AdminDashboard />
                </RequireRole>
              }
            />
            <Route
              path="/admin/review"
              element={
                <RequireRole role="admin">
                  <AdminReview />
                </RequireRole>
              }
            />
            <Route
              path="/organization/dashboard"
              element={
                <RequireRole role="organization">
                  <OrganizationDashboard />
                </RequireRole>
              }
            />
          </Route>

          <Route path="*" element={<Navigate to="/report" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
