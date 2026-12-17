import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, BookOpen, Check, Lightbulb, MessageCircle, RotateCcw, Send } from "lucide-react";
import PageHeader from "../components/PageHeader";
import { QuestionAnswer, QuestionReview } from "../components/QuestionView";
import { Alert, ErrorState, Loading } from "../components/States";
import { ProgressBar } from "../components/Charts";
import { errorMessage, useApi } from "../hooks/useApi";
import { api } from "../services/api";
import type { PublicQuestion, QuizResult } from "../services/types";

export function AptitudeHome() {
  const { data, error, loading, reload } = useApi(() => api.categories());
  const [tab, setTab] = useState("quant");
  if (loading) return <Loading />;
  if (error || !data) return <ErrorState message={error ?? "No data"} onRetry={reload} />;
  const category = data.find((c) => c.id === tab) ?? data[0];
  return (
    <>
      <PageHeader title="Aptitude Academy" subtitle="Read the notes, then test yourself with a quiz on each topic." />
      <div className="tabs" role="tablist">
        {data.map((c) => (
          <button key={c.id} role="tab" aria-selected={c.id === category.id} className={`tab ${c.id === category.id ? "active" : ""}`} onClick={() => setTab(c.id)}>
            {c.title} <span className="small">({c.topics_started}/{c.topics.length})</span>
          </button>
        ))}
      </div>
      <p className="muted">{category.description}</p>
      <div className="grid cols-3">
        {category.topics.map((t) => (
          <Link key={t.slug} to={`/app/aptitude/${category.id}/${t.slug}`} className="card">
            <div className="row between"><h3 style={{ margin: 0 }}>{t.title}</h3>{t.attempts > 0 && <span className="badge gold">Best {t.best_score}%</span>}</div>
            <p className="muted small" style={{ margin: ".5rem 0" }}>{t.summary}</p>
            <div className="small muted">{t.question_count} questions - {t.attempts} attempt{t.attempts === 1 ? "" : "s"}</div>
          </Link>
        ))}
      </div>
    </>
  );
}

export function TopicPage() {
  const { category, topic } = useParams();
  const navigate = useNavigate();
  const slug = topic ?? "";
  const material = useApi(() => api.topic(slug), [slug]);
  const [mode, setMode] = useState<"learn" | "quiz">("learn");
  const [questions, setQuestions] = useState<PublicQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [result, setResult] = useState<QuizResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  useEffect(() => { setMode("learn"); setResult(null); setAnswers({}); setMsg(""); }, [slug]);

  async function startQuiz() {
    setBusy(true); setMsg(""); setResult(null); setAnswers({});
    try {
      const r = await api.topicQuestions(slug);
      setQuestions(r.questions);
      setMode("quiz");
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (e) { setMsg(errorMessage(e)); } finally { setBusy(false); }
  }

  async function submit() {
    setBusy(true); setMsg("");
    try {
      const payload = questions.map((q) => ({ question_id: q.id, selected_index: answers[q.id] ?? null }));
      setResult(await api.submitQuiz(slug, payload));
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (e) { setMsg(errorMessage(e)); } finally { setBusy(false); }
  }

  if (material.loading) return <Loading />;
  if (material.error || !material.data) return <ErrorState message={material.error ?? "Topic not found"} onRetry={material.reload} />;
  const m = material.data;
  const answered = Object.keys(answers).length;

  return (
    <div className="stack">
      <Link to="/app/aptitude" className="btn btn-ghost btn-sm"><ArrowLeft size={16} /> All topics</Link>
      <PageHeader title={m.title} subtitle={m.summary} action={
        <div className="row">
          <Link className="btn btn-outline btn-sm" to={`/app/tutor?topic=${m.slug}`}><MessageCircle size={16} /> Ask the tutor</Link>
          {mode === "learn" ? <button className="btn btn-primary" onClick={startQuiz} disabled={busy}><Check size={18} /> Take the quiz</button>
            : <button className="btn btn-outline" onClick={() => { setMode("learn"); setResult(null); }}><BookOpen size={18} /> Back to notes</button>}
        </div>
      } />
      {msg && <Alert>{msg}</Alert>}

      {mode === "learn" && (
        <>
          <section className="card">
            <h2><Lightbulb size={20} style={{ verticalAlign: "-3px" }} /> Key ideas</h2>
            <ul className="bullets">{m.key_points.map((k, i) => <li key={i}>{k}</li>)}</ul>
          </section>
          <section className="card">
            <h2>Solved examples</h2>
            {m.examples.map((ex, i) => (
              <div key={i} className="explain" style={{ marginBottom: ".8rem" }}>
                <strong>Q{i + 1}. {ex.question}</strong><br />{ex.solution}
              </div>
            ))}
          </section>
          <div><button className="btn btn-primary" onClick={startQuiz} disabled={busy}>Ready? Take the practice quiz</button></div>
        </>
      )}

      {mode === "quiz" && !result && (
        <section className="card">
          <div className="row between mb"><strong>{answered} of {questions.length} answered</strong><span className="muted small">Answers are shown after you submit.</span></div>
          <ProgressBar percent={(answered / Math.max(1, questions.length)) * 100} label="Questions answered" />
          <div className="mt">
            {questions.map((q, i) => (
              <QuestionAnswer key={q.id} index={i} question={q} selected={answers[q.id]} onSelect={(o) => setAnswers({ ...answers, [q.id]: o })} />
            ))}
          </div>
          <button className="btn btn-primary" onClick={submit} disabled={busy}><Send size={18} /> {busy ? "Submitting..." : "Submit answers"}</button>
          {answered < questions.length && <p className="hint mt">Unanswered questions count as incorrect.</p>}
        </section>
      )}

      {mode === "quiz" && result && (
        <>
          <section className="card accent center">
            <h2>You scored {result.score} / {result.total}</h2>
            <p style={{ fontSize: "1.2rem" }}>{result.percentage}% - {result.percentage >= 75 ? "Great work!" : result.percentage >= 50 ? "Good effort. Review the explanations below." : "Keep practising. Re-read the notes and try again."}</p>
            <div className="row" style={{ justifyContent: "center" }}>
              <button className="btn btn-secondary" onClick={startQuiz}><RotateCcw size={18} /> Try new questions</button>
              <button className="btn btn-outline" style={{ color: "var(--sand)", borderColor: "var(--sand)" }} onClick={() => navigate(`/app/aptitude`)}>Choose another topic</button>
            </div>
          </section>
          {result.results.map((q, i) => <QuestionReview key={q.id} index={i} q={q} />)}
        </>
      )}
      <span className="sr-only">{category}</span>
    </div>
  );
}
