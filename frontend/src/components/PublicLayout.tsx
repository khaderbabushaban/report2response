import { Link, Outlet, useLocation } from "react-router-dom";
import { AnimatePresence, motion } from "motion/react";
import { pageVariants } from "../lib/motion";

export function PublicLayout() {
  const location = useLocation();

  return (
    <div>
      <div className="topbar-simple">
        <Link to="/report" className="wordmark">
          <span className="mark">R2</span>
          Report2Response
        </Link>
        <div className="nav-links">
          <Link to="/report">Submit a complaint</Link>
          <Link to="/login">Staff login</Link>
        </div>
      </div>
      <AnimatePresence mode="wait">
        <motion.div key={location.pathname} variants={pageVariants} initial="initial" animate="animate" exit="exit">
          <Outlet />
        </motion.div>
      </AnimatePresence>
    </div>
  );
}
