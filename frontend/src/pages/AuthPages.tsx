import { useState, type FormEvent } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { Eye, EyeOff, LogIn, UserPlus } from "lucide-react";
import Logo from "../components/Logo";
import { Alert } from "../components/States";
import { useAuth } from "../context/AuthContext";
import { errorMessage } from "../hooks/useApi";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

function PasswordInput({ id, value, onChange, autoComplete }: { id: string; value: string; onChange: (v: string) => void; autoComplete: string }) {
  const [show, setShow] = useState(false);
  return (
    <div style={{ position: "relative" }}>
      <input id={id} className="input" type={show ? "text" : "password"} value={value} autoComplete={autoComplete}
        onChange={(e) => onChange(e.target.value)} style={{ paddingRight: "3rem" }} />
      <button type="button" className="btn btn-ghost btn-sm" onClick={() => setShow(!show)} aria-label={show ? "Hide password" : "Show password"}
        style={{ position: "absolute", right: 4, top: 4 }}>
        {show ? <EyeOff size={18} /> : <Eye size={18} />}
      </button>
    </div>
  );
}

function Shell({ title, subtitle, children }: { title: string; subtitle: string; children: React.ReactNode }) {
  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="center mb"><Link to="/" aria-label="Back to home"><Logo size={44} showTagline /></Link></div>
        <div className="card">
          <h1 style={{ fontSize: "1.7rem" }}>{title}</h1>
          <p className="muted">{subtitle}</p>
          {children}
        </div>
      </div>
    </div>
  );
}

export function LoginPage() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const from = (location.state as { from?: string } | null)?.from ?? "/app";
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState<{ email?: string; password?: string }>({});
  const [serverError, setServerError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/app" replace />;

  async function submit(e: FormEvent) {
    e.preventDefault();
    const next: typeof errors = {};
    if (!EMAIL_RE.test(email.trim())) next.email = "Enter a valid email address.";
    if (!password) next.password = "Enter your password.";
    setErrors(next);
    setServerError("");
    if (Object.keys(next).length) return;
    setBusy(true);
    try {
      await login(email.trim(), password);
      navigate(from, { replace: true });
    } catch (err) {
      setServerError(errorMessage(err));
    } finally { setBusy(false); }
  }

  return (
    <Shell title="Welcome back" subtitle="Log in to continue learning.">
      <form onSubmit={submit} noValidate>
        {serverError && <div className="mb"><Alert>{serverError}</Alert></div>}
        <div className="field">
          <label htmlFor="email">Email</label>
          <input id="email" className="input" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} aria-invalid={!!errors.email} />
          {errors.email && <span className="field-error">{errors.email}</span>}
        </div>
        <div className="field">
          <label htmlFor="password">Password</label>
          <PasswordInput id="password" value={password} onChange={setPassword} autoComplete="current-password" />
          {errors.password && <span className="field-error">{errors.password}</span>}
        </div>
        <button className="btn btn-primary btn-block" disabled={busy}><LogIn size={18} /> {busy ? "Logging in..." : "Log in"}</button>
      </form>
      <p className="center mt small">New to ThinkBot? <Link to="/register">Create an account</Link></p>
    </Shell>
  );
}

export function RegisterPage() {
  const { user, register } = useAuth();
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [serverError, setServerError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/app" replace />;

  const checks = [
    { ok: password.length >= 8, text: "At least 8 characters" },
    { ok: /[A-Za-z]/.test(password), text: "A letter" },
    { ok: /\d/.test(password), text: "A number" },
  ];

  async function submit(e: FormEvent) {
    e.preventDefault();
    const next: Record<string, string> = {};
    if (name.trim().length < 2) next.name = "Enter your name (at least 2 characters).";
    if (!EMAIL_RE.test(email.trim())) next.email = "Enter a valid email address.";
    if (!checks.every((c) => c.ok)) next.password = "Your password does not meet the rules below.";
    if (confirm !== password) next.confirm = "The two passwords do not match.";
    setErrors(next);
    setServerError("");
    if (Object.keys(next).length) return;
    setBusy(true);
    try {
      await register(name.trim(), email.trim(), password);
      navigate("/app", { replace: true });
    } catch (err) {
      setServerError(errorMessage(err));
    } finally { setBusy(false); }
  }

  return (
    <Shell title="Create your account" subtitle="It is free and takes less than a minute.">
      <form onSubmit={submit} noValidate>
        {serverError && <div className="mb"><Alert>{serverError}</Alert></div>}
        <div className="field">
          <label htmlFor="name">Full name</label>
          <input id="name" className="input" autoComplete="name" value={name} onChange={(e) => setName(e.target.value)} aria-invalid={!!errors.name} />
          {errors.name && <span className="field-error">{errors.name}</span>}
        </div>
        <div className="field">
          <label htmlFor="email">Email</label>
          <input id="email" className="input" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} aria-invalid={!!errors.email} />
          {errors.email && <span className="field-error">{errors.email}</span>}
        </div>
        <div className="field">
          <label htmlFor="password">Password</label>
          <PasswordInput id="password" value={password} onChange={setPassword} autoComplete="new-password" />
          <ul className="hint" style={{ margin: ".2rem 0 0", paddingLeft: "1.1rem" }}>
            {checks.map((c) => <li key={c.text}>{c.ok ? "✓" : "•"} {c.text}</li>)}
          </ul>
          {errors.password && <span className="field-error">{errors.password}</span>}
        </div>
        <div className="field">
          <label htmlFor="confirm">Confirm password</label>
          <PasswordInput id="confirm" value={confirm} onChange={setConfirm} autoComplete="new-password" />
          {errors.confirm && <span className="field-error">{errors.confirm}</span>}
        </div>
        <button className="btn btn-primary btn-block" disabled={busy}><UserPlus size={18} /> {busy ? "Creating account..." : "Create account"}</button>
      </form>
      <p className="center mt small">Already registered? <Link to="/login">Log in</Link></p>
    </Shell>
  );
}
