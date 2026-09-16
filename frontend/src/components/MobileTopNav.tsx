import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { LayoutDashboard, ListChecks, LogOut, Menu, Send, X } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

export function MobileTopNav({ reviewCount }: { reviewCount?: number }) {
  const { auth, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  if (!auth) return null;

  const items =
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
    <div className="mobile-topbar">
      <div className="mobile-topbar__bar">
        <Link to="/report" className="wordmark">
          <span className="mark">R2</span>
          Report2Response
        </Link>
        <button className="mobile-topbar__toggle" onClick={() => setOpen((v) => !v)} aria-label="Menu">
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
      </div>
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.18 }}
            className="mobile-topbar__menu"
          >
            {items.map((item) => (
              <Link key={item.to} to={item.to} className="sidebar__link" onClick={() => setOpen(false)}>
                {item.icon}
                {item.label}
                {!!item.badge && <span className="sidebar__badge">{item.badge}</span>}
              </Link>
            ))}
            <Link to="/report" className="sidebar__link" onClick={() => setOpen(false)}>
              <Send size={17} /> Submit a complaint
            </Link>
            <button className="sidebar__logout" onClick={handleLogout}>
              <LogOut size={15} /> Log out
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
