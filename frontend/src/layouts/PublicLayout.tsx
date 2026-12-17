import { Link, Outlet } from "react-router-dom";
import Logo from "../components/Logo";
import { useAuth } from "../context/AuthContext";

export default function PublicLayout() {
  const { user } = useAuth();
  return (
    <>
      <header style={{ background: "var(--surface)", borderBottom: "1px solid var(--sand)" }}>
        <nav className="pub-nav" aria-label="Main">
          <Link to="/" aria-label="ThinkBot home"><Logo /></Link>
          <div className="pub-links">
            <a className="link" href="/#features">Features</a>
            <a className="link" href="/#how">How it works</a>
            <a className="link" href="/#why">Why ThinkBot</a>
            {user ? (
              <Link className="btn btn-primary btn-sm" to="/app">Go to dashboard</Link>
            ) : (
              <>
                <Link className="btn btn-outline btn-sm" to="/login">Log in</Link>
                <Link className="btn btn-primary btn-sm" to="/register">Sign up free</Link>
              </>
            )}
          </div>
        </nav>
      </header>
      <Outlet />
      <footer className="footer">
        <div className="wrap footer-grid">
          <div>
            <Logo light showTagline />
            <p style={{ marginTop: ".8rem", maxWidth: 380 }}>A free learning companion for aptitude, programming, debugging and placement preparation.</p>
          </div>
          <div>
            <h3 style={{ color: "var(--sand)" }}>Explore</h3>
            <p><a href="/#features">Features</a><br /><a href="/#how">How it works</a><br /><a href="/#why">Why ThinkBot</a></p>
          </div>
          <div>
            <h3 style={{ color: "var(--sand)" }}>Account</h3>
            <p><Link to="/login">Log in</Link><br /><Link to="/register">Create an account</Link></p>
          </div>
        </div>
        <div className="wrap small" style={{ marginTop: "1.5rem", opacity: 0.85 }}>
          &copy; {new Date().getFullYear()} ThinkBot. Built for students. The tutor is rule-based and is not a live AI model.
        </div>
      </footer>
    </>
  );
}
