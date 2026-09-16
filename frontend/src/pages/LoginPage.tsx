import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "motion/react";
import { LogIn, ShieldCheck } from "lucide-react";
import { ApiError } from "../api";
import { useAuth } from "../auth";
import { cardEntrance, fadeIn } from "../lib/motion";

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const role = await login(email, password);
      navigate(role === "admin" ? "/admin/dashboard" : "/organization/dashboard");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Login failed. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div>
      <div className="hero-band" style={{ paddingBottom: 24 }}>
        <div className="hero-band__inner">
          <div className="eyebrow"><ShieldCheck size={13} style={{ verticalAlign: -2 }} /> Staff access</div>
          <h1 style={{ fontSize: "1.6rem" }}>Log in</h1>
          <p>For administrators and response organizations. Citizens don't need an account.</p>
        </div>
      </div>

      <div className="shell-narrow">
        {error && (
          <motion.div variants={fadeIn} initial="initial" animate="animate" className="error-box">{error}</motion.div>
        )}

        <motion.form onSubmit={handleSubmit} className="card" variants={cardEntrance} initial="initial" animate="animate">
          <div className="field">
            <label htmlFor="email">Email</label>
            <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoFocus />
          </div>
          <div className="field">
            <label htmlFor="password">Password</label>
            <input id="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </div>
          <button className="btn" type="submit" disabled={submitting}>
            {submitting ? <span className="spinner" /> : <LogIn size={15} />}
            {submitting ? "Logging in…" : "Log in"}
          </button>
        </motion.form>
      </div>
    </div>
  );
}
