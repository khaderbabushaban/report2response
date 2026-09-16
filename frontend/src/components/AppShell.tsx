import { Outlet, useLocation } from "react-router-dom";
import { AnimatePresence, motion } from "motion/react";
import { Sidebar } from "./Sidebar";
import { MobileTopNav } from "./MobileTopNav";
import { pageVariants } from "../lib/motion";

export function AppShell() {
  const location = useLocation();

  return (
    <div className="app-shell">
      <Sidebar />
      <div className="main-area">
        <MobileTopNav />
        <AnimatePresence mode="wait">
          <motion.div key={location.pathname} variants={pageVariants} initial="initial" animate="animate" exit="exit">
            <Outlet />
          </motion.div>
        </AnimatePresence>
      </div>
    </div>
  );
}
