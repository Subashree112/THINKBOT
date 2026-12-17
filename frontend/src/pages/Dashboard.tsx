import { Link } from "react-router-dom";
import { Bug, Calculator, CheckCircle2, Circle, Code2, MessageCircle, Sparkles, Timer, BarChart3, ArrowRight } from "lucide-react";
import { Ring, ProgressBar } from "../components/Charts";
import { ErrorState, Loading } from "../components/States";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";

const MODULES = [
  { to: "/app/aptitude", title: "Aptitude Academy", text: "Quant, logic and verbal practice", icon: Calculator },
  { to: "/app/programming", title: "Programming Academy", text: "Python, Java, C and C++", icon: Code2 },
  { to: "/app/debugging", title: "Debugging Lab", text: "Find and fix the bug", icon: Bug },
  { to: "/app/tutor", title: "ThinkBot Tutor", text: "Ask a question", icon: MessageCircle },
  { to: "/app/mock-tests", title: "Mock Tests", text: "Timed placement practice", icon: Timer },
  { to: "/app/progress", title: "Progress", text: "Charts and analytics", icon: BarChart3 },
];

function when(iso: string) {
  const d = new Date(iso);
  return d.toLocaleString(undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

export default function Dashboard() {
  const { data, error, loading, reload } = useApi(() => api.dashboard());
  if (loading) return <Loading label="Loading your dashboard..." />;
  if (error || !data) return <ErrorState message={error ?? "No data"} onRetry={reload} />;
  const { user, progress: p } = data;

  return (
    <div className="stack">
      <header>
        <h1>Welcome, {user.name.split(" ")[0]}!</h1>
        <p className="muted">{p.is_new_account ? "Your learning journey starts here." : "Here is how your preparation is going."}</p>
      </header>

      {p.is_new_account && (
        <section className="card accent" aria-label="Getting started">
          <h2><Sparkles size={20} style={{ verticalAlign: "-3px" }} /> Let's get you started</h2>
          <p>You have no activity yet, so there are no statistics to show. Pick one of these first steps:</p>
          <div className="grid cols-3">
            {p.recommendations.map((r) => (
              <Link key={r.title} to={r.link} className="card" style={{ color: "var(--burgundy)" }}>
                <h3>{r.title}</h3><p className="muted" style={{ marginBottom: ".5rem" }}>{r.text}</p>
                <span className="badge dark">Start <ArrowRight size={12} /></span>
              </Link>
            ))}
          </div>
        </section>
      )}

      <section className="grid cols-4" aria-label="Summary">
        <div className="card stat"><span className="value">{p.overview.attempted}</span><span className="label">Questions attempted</span></div>
        <div className="card stat"><span className="value">{p.overview.correct}</span><span className="label">Correct answers</span></div>
        <div className="card stat"><span className="value">{p.overview.accuracy}%</span><span className="label">Accuracy</span></div>
        <div className="card stat"><span className="value">{p.mock_tests.count}</span><span className="label">Mock tests taken</span></div>
      </section>

      <section className="grid cols-3" aria-label="Progress by module">
        <div className="card">
          <div className="row between"><h3>Aptitude</h3><span className="badge">{p.aptitude.accuracy}% accuracy</span></div>
          <div className="row" style={{ justifyContent: "center", margin: ".5rem 0" }}><Ring percent={p.aptitude.percent_topics_tried} label="Aptitude topics tried" /></div>
          <p className="muted small center" style={{ margin: 0 }}>{p.aptitude.topics_tried} of {p.aptitude.topics_total} topics practised</p>
        </div>
        <div className="card">
          <div className="row between"><h3>Programming</h3><span className="badge">{p.programming.completed}/{p.programming.total} lessons</span></div>
          <div className="row" style={{ justifyContent: "center", margin: ".5rem 0" }}><Ring percent={p.programming.percent} label="Programming lessons completed" /></div>
          <p className="muted small center" style={{ margin: 0 }}>Lessons completed across 4 languages</p>
        </div>
        <div className="card">
          <div className="row between"><h3>Debugging</h3><span className="badge">{p.debugging.accuracy}% accuracy</span></div>
          <div className="row" style={{ justifyContent: "center", margin: ".5rem 0" }}><Ring percent={p.debugging.percent_solved} label="Debugging exercises solved" /></div>
          <p className="muted small center" style={{ margin: 0 }}>{p.debugging.solved} of {p.debugging.total_exercises} exercises fixed - score {p.debugging.score}</p>
        </div>
      </section>

      <div className="grid cols-2">
        <section className="card" aria-label="Daily goals">
          <h2>Daily goals</h2>
          <ul className="list">
            {p.daily_goals.map((g) => (
              <li key={g.id}>
                {g.completed ? <CheckCircle2 size={22} color="#B8AB38" /> : <Circle size={22} />}
                <div style={{ flex: 1 }}>
                  <div className="row between"><span>{g.label}</span><strong>{g.done}/{g.target}</strong></div>
                  <ProgressBar percent={(g.done / g.target) * 100} label={g.label} />
                </div>
              </li>
            ))}
          </ul>
        </section>
        <section className="card" aria-label="Recommendations">
          <h2>Recommended for you</h2>
          {p.is_new_account ? <p className="muted">Recommendations are shown above until you start practising.</p> : (
            <ul className="list">
              {p.recommendations.map((r) => (
                <li key={r.title}><div><Link to={r.link}><strong>{r.title}</strong></Link><br /><span className="muted small">{r.text}</span></div></li>
              ))}
            </ul>
          )}
        </section>
      </div>

      <section className="card" aria-label="Recent activity">
        <h2>Recent activity</h2>
        {p.recent_activity.length === 0 ? <p className="muted">Nothing yet. Your quizzes, lessons, debugging attempts and tests will appear here.</p> : (
          <ul className="list">
            {p.recent_activity.map((a, i) => (
              <li key={i}><span className="badge">{a.type}</span><span style={{ flex: 1 }}>{a.text}</span><span className="muted small">{when(a.when)}</span></li>
            ))}
          </ul>
        )}
      </section>

      <section aria-label="Quick access">
        <h2>Quick access</h2>
        <div className="grid cols-3">
          {MODULES.map(({ to, title, text, icon: Icon }) => (
            <Link to={to} className="card" key={to}>
              <div className="row" style={{ flexWrap: "nowrap" }}>
                <span className="badge dark" style={{ padding: ".55rem" }}><Icon size={22} /></span>
                <div><h3 style={{ margin: 0 }}>{title}</h3><span className="muted small">{text}</span></div>
              </div>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
