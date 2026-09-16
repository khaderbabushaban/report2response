import type { ReactNode } from "react";
import { motion } from "motion/react";
import { LayoutDashboard, ListChecks, LogOut, Send } from "lucide-react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

interface NavItem {
  to: string;
  label: string;
  icon: ReactNode;
  badge?: number;
}

export function Sidebar({ reviewCount }: { reviewCount?: number }) {
  const { auth, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  if (!auth) return null;

  const items: NavItem[] =
    auth.role === "admin"
      ? [
          { to: "/admin/dashboard", label: "Dashboard", icon: <LayoutDashboard size={17} /> },
          { to: "/admin/review", label: "Review queue", icon: <ListChecks size={17} />, badge: reviewCount },
        ]
      : [{ to: "/organization/dashboard", label: "My complaints", icon: <LayoutDashboard size={17} /> }];

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <aside className="sidebar">
      <Link to="/report" className="sidebar__brand">
        <span className="mark">R2</span>
        <span className="name">Report2Response</span>
      </Link>

      <nav className="sidebar__nav">
        {items.map((item) => {
          const active = location.pathname === item.to;
          return (
            <Link key={item.to} to={item.to} className={`sidebar__link${active ? " active" : ""}`} style={{ position: "relative" }}>
              {active && (
                <motion.span
                  layoutId="sidebar-active"
                  transition={{ type: "spring", stiffness: 500, damping: 40 }}
                  style={{
                    position: "absolute",
                    inset: 0,
                    background: "var(--primary-surface)",
                    borderRadius: "var(--radius-sm)",
                    zIndex: 0,
                  }}
                />
              )}
              <span style={{ position: "relative", zIndex: 1, display: "flex", alignItems: "center", gap: 10, width: "100%" }}>
                {item.icon}
                {item.label}
                {!!item.badge && <span className="sidebar__badge">{item.badge}</span>}
              </span>
            </Link>
          );
        })}
      </nav>

      <div className="sidebar__footer">
        <Link to="/report" className="sidebar__link">
          <Send size={17} /> Submit a complaint
        </Link>
        <div className="sidebar__user">
          <strong>{auth.role === "admin" ? "Administrator" : "Organization"}</strong>
          Signed in
        </div>
        <button className="sidebar__logout" onClick={handleLogout}>
          <LogOut size={15} /> Log out
        </button>
      </div>
    </aside>
  );
}
