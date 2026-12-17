import { Link } from "react-router-dom";
import PageHeader from "../components/PageHeader";
import { BarList, Columns, Ring } from "../components/Charts";
import { EmptyState, ErrorState, Loading } from "../components/States";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";

export default function ProgressPage() {
  const { data: p, error, loading, reload } = useApi(() => api.progress());
  if (loading) return <Loading />;
  if (error || !p) return <ErrorState message={error ?? "No data"} onRetry={reload} />;

  if (p.is_new_account) {
    return (
      <>
        <PageHeader title="Progress and analytics" subtitle="Your statistics appear here as you practise." />
        <div className="card"><EmptyState title="No data yet" text="Answer a quiz, finish a lesson, fix a bug or take a mock test and your charts will appear." action={<Link className="btn btn-primary" to="/app/aptitude">Start with Aptitude</Link>} /></div>
      </>
    );
  }
  const weakest = p.topics.filter((t) => t.attempted >= 1).slice(0, 8);
  return (
    <div className="stack">
      <PageHeader title="Progress and analytics" subtitle="Every number here is calculated from your own saved attempts." />
      <section className="grid cols-4">
        <div className="card stat"><span className="value">{p.overview.attempted}</span><span className="label">Questions attempted</span></div>
        <div className="card stat"><span className="value">{p.overview.correct}</span><span className="label">Correct</span></div>
        <div className="card stat"><span className="value">{p.overview.incorrect}</span><span className="label">Incorrect</span></div>
        <div className="card stat"><span className="value">{p.overview.accuracy}%</span><span className="label">Overall accuracy</span></div>
      </section>

      <div className="grid cols-2">
        <section className="card">
          <h2>Accuracy by section</h2>
          <BarList items={p.aptitude.categories.map((c) => ({ label: c.title, value: c.accuracy, detail: c.attempted ? `${c.accuracy}% (${c.attempted})` : "none yet" }))} />
        </section>
        <section className="card">
          <h2>Lesson completion</h2>
          <BarList items={p.programming.languages.map((l) => ({ label: l.title, value: l.percent, detail: `${l.completed}/${l.total}` }))} />
          <p className="muted small mt" style={{ marginBottom: 0 }}>{p.programming.completed} of {p.programming.total} lessons completed.</p>
        </section>
      </div>

      <section className="card">
        <h2>Topic-wise performance</h2>
        <p className="muted small">Weakest topics first. Practise the ones at the top.</p>
        {weakest.length === 0 ? <p className="muted">Take a quiz to see topic results.</p> : (
          <div className="table-wrap">
            <table className="table">
              <thead><tr><th>Topic</th><th>Attempted</th><th>Correct</th><th>Accuracy</th></tr></thead>
              <tbody>
                {p.topics.map((t) => (
                  <tr key={`${t.category}-${t.topic}`}>
                    <td>{t.category === "programming" ? t.title : <Link to={`/app/aptitude/${t.category}/${t.topic}`}>{t.title}</Link>}</td>
                    <td>{t.attempted}</td><td>{t.correct}</td><td><strong>{t.accuracy}%</strong></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <div className="grid cols-2">
        <section className="card">
          <h2>Debugging performance</h2>
          <div className="row" style={{ justifyContent: "center" }}><Ring percent={p.debugging.percent_solved} label="Debugging exercises solved" /></div>
          <p className="center muted" style={{ marginBottom: 0 }}>{p.debugging.solved}/{p.debugging.total_exercises} exercises fixed - {p.debugging.attempts} attempts - {p.debugging.accuracy}% success rate - score {p.debugging.score}</p>
        </section>
        <section className="card">
          <h2>Mock-test history</h2>
          {p.mock_tests.history.length === 0 ? <EmptyState title="No tests yet" text="Your scores will be charted here." action={<Link className="btn btn-primary btn-sm" to="/app/mock-tests">Take a test</Link>} /> : (
            <>
              <Columns dark items={[...p.mock_tests.history].reverse().slice(-8).map((h, i) => ({ label: `#${i + 1}`, value: h.percentage }))} />
              <p className="muted small mt" style={{ marginBottom: 0 }}>Best score: {p.mock_tests.best_percentage}%</p>
            </>
          )}
        </section>
      </div>

      <section className="card">
        <h2>Recent activity</h2>
        <ul className="list">{p.recent_activity.map((a, i) => <li key={i}><span className="badge">{a.type}</span><span>{a.text}</span></li>)}</ul>
      </section>
    </div>
  );
}
