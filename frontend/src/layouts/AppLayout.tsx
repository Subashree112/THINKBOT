import { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { BarChart3, Bug, Calculator, Code2, GraduationCap, LayoutDashboard, LogOut, Menu, MessageCircle, Timer, X } from "lucide-react";
import Logo from "../components/Logo";
import { useAuth } from "../context/AuthContext";

const NAV = [
  { to: "/app", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/app/aptitude", label: "Aptitude Academy", icon: Calculator },
  { to: "/app/programming", label: "Programming Academy", icon: Code2 },
  { to: "/app/debugging", label: "Debugging Lab", icon: Bug },
  { to: "/app/tutor", label: "ThinkBot Tutor", icon: MessageCircle },
  { to: "/app/mock-tests", label: "Mock Tests", icon: Timer },
  { to: "/app/progress", label: "Progress", icon: BarChart3 },
];

export default function AppLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [open, setOpen] = useState(false);

  useEffect(() => { setOpen(false); window.scrollTo(0, 0); }, [location.pathname]);

  const initials = (user?.name ?? "?").split(" ").map((p) => p[0]).slice(0, 2).join("").toUpperCase();

  async function handleLogout() {
    await logout();
    navigate("/", { replace: true });
  }

  return (
    <div className="shell">
      <aside className={`sidebar ${open ? "open" : ""}`} aria-label="Main navigation">
        <div className="brand row between">
          <Logo light />
          <button className="btn btn-ghost btn-sm menu-btn" style={{ color: "var(--sand)" }} onClick={() => setOpen(false)} aria-label="Close menu"><X size={20} /></button>
        </div>
        <nav className="nav">
          {NAV.map(({ to, label, icon: Icon, end }) => (
            <NavLink key={to} to={to} end={end} className={({ isActive }) => (isActive ? "active" : "")}>
              <Icon size={20} /> {label}
            </NavLink>
          ))}
        </nav>
        <div className="foot">
          <div style={{ marginBottom: ".6rem" }}><GraduationCap size={14} style={{ verticalAlign: "-2px" }} /> Learn. Practise. Debug. Improve.</div>
          <button className="btn btn-sm btn-secondary btn-block" onClick={handleLogout}><LogOut size={16} /> Log out</button>
        </div>
      </aside>
      <div className={`scrim ${open ? "open" : ""}`} onClick={() => setOpen(false)} aria-hidden="true" />
      <div className="main">
        <header className="topbar">
          <button className="btn btn-outline btn-sm menu-btn" onClick={() => setOpen(true)} aria-label="Open menu"><Menu size={20} /></button>
          <span className="muted hide-sm">Welcome back, <strong style={{ color: "var(--burgundy)" }}>{user?.name.split(" ")[0]}</strong></span>
          <div className="profile">
            <div style={{ textAlign: "right", lineHeight: 1.2 }} className="hide-sm">
              <strong>{user?.name}</strong><br /><span className="muted small">{user?.email}</span>
            </div>
            <div className="avatar" aria-hidden="true">{initials}</div>
            <button className="btn btn-outline btn-sm" onClick={handleLogout}><LogOut size={16} /> <span className="hide-sm">Log out</span></button>
          </div>
        </header>
        <main className="content" id="main"><Outlet /></main>
      </div>
    </div>
  );
}
