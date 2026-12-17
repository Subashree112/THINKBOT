import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, ArrowRight, Clock, Play, RotateCcw, Send } from "lucide-react";
import Modal from "../components/Modal";
import PageHeader from "../components/PageHeader";
import { BarList, Columns } from "../components/Charts";
import { QuestionAnswer, QuestionReview } from "../components/QuestionView";
import { Alert, EmptyState, ErrorState, Loading } from "../components/States";
import { errorMessage, useApi } from "../hooks/useApi";
import { api } from "../services/api";
import type { MockResult, MockTestData } from "../services/types";

export function fmtTime(total: number) {
  const m = Math.floor(total / 60);
  const s = Math.max(0, total % 60);
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

export function MockHome() {
  const navigate = useNavigate();
  const history = useApi(() => api.mockHistory());
  const active = useApi(() => api.mockActive());
  const [perSection, setPerSection] = useState(5);
  const [minutes, setMinutes] = useState(20);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  async function start() {
    setBusy(true); setMsg("");
    try {
      const t = await api.mockStart(perSection, minutes);
      navigate(`/app/mock-tests/${t.id}/take`);
    } catch (e) { setMsg(errorMessage(e)); setBusy(false); }
  }

  return (
    <div className="stack">
      <PageHeader title="Mock Tests" subtitle="Timed practice across Quantitative, Logical, Verbal and Programming questions." />
      {active.data && (
        <Alert kind="info">
          <Clock size={18} style={{ flex: "none" }} />
          <span style={{ flex: 1 }}>You have an unfinished test with {fmtTime(active.data.remaining_seconds)} left.</span>
          <Link className="btn btn-primary btn-sm" to={`/app/mock-tests/${active.data.id}/take`}>Resume</Link>
        </Alert>
      )}
      <section className="card">
        <h2>Start a new test</h2>
        <div className="grid cols-2">
          <div className="field">
            <label htmlFor="per">Questions per section</label>
            <select id="per" className="select" value={perSection} onChange={(e) => setPerSection(Number(e.target.value))}>
              {[3, 5, 8, 10].map((n) => <option key={n} value={n}>{n} per section ({n * 4} questions)</option>)}
            </select>
          </div>
          <div className="field">
            <label htmlFor="mins">Time limit</label>
            <select id="mins" className="select" value={minutes} onChange={(e) => setMinutes(Number(e.target.value))}>
              {[10, 15, 20, 30, 45, 60].map((n) => <option key={n} value={n}>{n} minutes</option>)}
            </select>
          </div>
        </div>
        <p className="hint">Questions are picked at random. Answers are hidden until you submit.</p>
        {msg && <Alert>{msg}</Alert>}
        <button className="btn btn-primary" onClick={start} disabled={busy}><Play size={18} /> {busy ? "Preparing..." : "Start test"}</button>
      </section>

      <section className="card">
        <h2>Your test history</h2>
        {history.loading ? <Loading /> : history.error || !history.data ? <ErrorState message={history.error ?? ""} onRetry={history.reload} /> :
          history.data.length === 0 ? <EmptyState title="No tests yet" text="Take your first mock test to see your history and trend here." /> : (
            <>
              <Columns items={[...history.data].reverse().slice(-10).map((h, i) => ({ label: `#${i + 1}`, value: h.percentage }))} />
              <div className="table-wrap mt">
                <table className="table">
                  <thead><tr><th>Date</th><th>Score</th><th>Accuracy</th><th>Time</th><th /></tr></thead>
                  <tbody>
                    {history.data.map((h) => (
                      <tr key={h.id}>
                        <td>{new Date(h.created_at).toLocaleDateString()}</td>
                        <td>{h.score}/{h.total} ({h.percentage}%)</td>
                        <td>{h.accuracy}%</td>
                        <td>{fmtTime(h.time_taken_seconds)}</td>
                        <td><Link to={`/app/mock-tests/${h.id}/result`}>Review</Link></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
      </section>
    </div>
  );
}

export function MockTake() {
  const { id } = useParams();
  const testId = Number(id);
  const navigate = useNavigate();
  const [test, setTest] = useState<MockTestData | null>(null);
  const [error, setError] = useState("");
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [current, setCurrent] = useState(0);
  const [remaining, setRemaining] = useState(0);
  const [confirm, setConfirm] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const submitted = useRef(false);
  const storeKey = `thinkbot_mock_${testId}`;

  // Load the test (resume if it is still running). Saved answers survive a page refresh.
  useEffect(() => {
    api.mockActive().then((t) => {
      if (!t || t.id !== testId) {
        api.mockDetail(testId).then((d) => {
          if ("submitted" in d && d.submitted) navigate(`/app/mock-tests/${testId}/result`, { replace: true });
          else setError("This test has expired or cannot be resumed.");
        }).catch((e) => setError(errorMessage(e)));
        return;
      }
      setTest(t); setRemaining(t.remaining_seconds);
      try { const saved = localStorage.getItem(storeKey); if (saved) setAnswers(JSON.parse(saved)); } catch { /* ignore */ }
    }).catch((e) => setError(errorMessage(e)));
  }, [testId, navigate, storeKey]);

  useEffect(() => { try { localStorage.setItem(storeKey, JSON.stringify(answers)); } catch { /* ignore */ } }, [answers, storeKey]);

  const submit = useCallback(async (auto: boolean) => {
    if (!test || submitted.current) return;
    submitted.current = true; setBusy(true); setMsg("");
    try {
      await api.mockSubmit(test.id, test.questions.map((q) => ({ question_id: q.id, selected_index: answers[q.id] ?? null })));
      try { localStorage.removeItem(storeKey); } catch { /* ignore */ }
      navigate(`/app/mock-tests/${test.id}/result`, { replace: true, state: { auto } });
    } catch (e) { submitted.current = false; setBusy(false); setConfirm(false); setMsg(errorMessage(e)); }
  }, [test, answers, navigate, storeKey]);

  // Countdown. When it reaches zero the test is submitted automatically.
  useEffect(() => {
    if (!test) return;
    const timer = setInterval(() => setRemaining((r) => Math.max(0, r - 1)), 1000);
    return () => clearInterval(timer);
  }, [test]);
  useEffect(() => { if (test && remaining === 0) void submit(true); }, [remaining, test, submit]);

  if (error) return <ErrorState message={error} onRetry={() => navigate("/app/mock-tests")} />;
  if (!test) return <Loading label="Loading your test..." />;

  const q = test.questions[current];
  const answeredCount = Object.keys(answers).length;
  const unanswered = test.questions.length - answeredCount;

  return (
    <div className="stack">
      <div className="row between">
        <div><h1 style={{ marginBottom: 0 }}>Mock Test</h1><span className="muted">{q.section_title} - question {current + 1} of {test.questions.length}</span></div>
        <div className={`timer ${remaining < 120 ? "low" : ""}`} role="timer" aria-label="Time remaining"><Clock size={18} style={{ verticalAlign: "-3px" }} /> {fmtTime(remaining)}</div>
      </div>
      {msg && <Alert>{msg}</Alert>}
      <div className="test-layout">
        <section className="card">
          <QuestionAnswer question={q} selected={answers[q.id]} onSelect={(o) => setAnswers({ ...answers, [q.id]: o })} />
          <div className="row between">
            <button className="btn btn-outline" onClick={() => setCurrent(current - 1)} disabled={current === 0}><ArrowLeft size={16} /> Previous</button>
            <button className="btn btn-ghost" onClick={() => { const a = { ...answers }; delete a[q.id]; setAnswers(a); }} disabled={answers[q.id] === undefined}><RotateCcw size={16} /> Clear answer</button>
            {current < test.questions.length - 1
              ? <button className="btn btn-primary" onClick={() => setCurrent(current + 1)}>Next <ArrowRight size={16} /></button>
              : <button className="btn btn-primary" onClick={() => setConfirm(true)}><Send size={16} /> Finish</button>}
          </div>
        </section>
        <aside className="card" aria-label="Question navigation">
          <h3>Questions</h3>
          <div className="palette">
            {test.questions.map((qq, i) => (
              <button key={qq.id} className={`pal ${answers[qq.id] !== undefined ? "answered" : ""} ${i === current ? "current" : ""}`} onClick={() => setCurrent(i)}
                aria-label={`Question ${i + 1}${answers[qq.id] !== undefined ? ", answered" : ", not answered"}`}>{i + 1}</button>
            ))}
          </div>
          <p className="hint mt">{answeredCount} answered, {unanswered} left</p>
          <button className="btn btn-primary btn-block" onClick={() => setConfirm(true)}><Send size={16} /> Submit test</button>
        </aside>
      </div>
      {confirm && (
        <Modal title="Submit your test?" onClose={() => setConfirm(false)}>
          <p>{unanswered > 0 ? `You have ${unanswered} unanswered question${unanswered === 1 ? "" : "s"}. They will count as incorrect.` : "You have answered every question."} You cannot change your answers after submitting.</p>
          <div className="row">
            <button className="btn btn-primary" onClick={() => void submit(false)} disabled={busy}>{busy ? "Submitting..." : "Yes, submit"}</button>
            <button className="btn btn-outline" onClick={() => setConfirm(false)} disabled={busy}>Keep working</button>
          </div>
        </Modal>
      )}
    </div>
  );
}

export function MockResultPage() {
  const { id } = useParams();
  const { data, error, loading, reload } = useApi(async () => {
    const d = await api.mockDetail(Number(id));
    if (!("submitted" in d) || !d.submitted) throw new Error("This test has not been submitted yet.");
    return d as MockResult;
  }, [id]);
  const [filter, setFilter] = useState<"all" | "wrong" | "unanswered">("all");
  if (loading) return <Loading />;
  if (error || !data) return <ErrorState message={error ?? "No result"} onRetry={reload} />;
  const review = data.review.filter((q) => filter === "all" ? true : filter === "wrong" ? q.selected_index !== null && !q.is_correct : q.selected_index === null);

  return (
    <div className="stack">
      <Link to="/app/mock-tests" className="btn btn-ghost btn-sm"><ArrowLeft size={16} /> Mock tests</Link>
      <section className="card accent center">
        <h1 style={{ color: "var(--sand)" }}>{data.score} / {data.total} correct</h1>
        <p style={{ fontSize: "1.2rem", marginBottom: 0 }}>{data.percentage}% overall</p>
      </section>
      <section className="grid cols-4">
        <div className="card stat"><span className="value">{data.accuracy}%</span><span className="label">Accuracy (of attempted)</span></div>
        <div className="card stat"><span className="value">{data.attempted}</span><span className="label">Attempted</span></div>
        <div className="card stat"><span className="value">{data.unanswered}</span><span className="label">Unanswered</span></div>
        <div className="card stat"><span className="value">{fmtTime(data.time_taken_seconds)}</span><span className="label">Time taken</span></div>
      </section>
      <section className="card">
        <h2>Section performance</h2>
        <BarList items={data.sections.map((s) => ({ label: s.title, value: s.percentage, detail: `${s.correct}/${s.total}` }))} />
      </section>
      <section>
        <div className="row between mb"><h2 style={{ margin: 0 }}>Review your answers</h2>
          <div className="tabs" style={{ margin: 0 }}>
            {(["all", "wrong", "unanswered"] as const).map((f) => <button key={f} className={`tab ${filter === f ? "active" : ""}`} onClick={() => setFilter(f)}>{f === "all" ? "All" : f === "wrong" ? "Incorrect" : "Unanswered"}</button>)}
          </div>
        </div>
        {review.length === 0 ? <EmptyState title="Nothing here" text="No questions match this filter." /> : review.map((q) => <QuestionReview key={q.id} index={data.review.indexOf(q)} q={q} />)}
      </section>
    </div>
  );
}
