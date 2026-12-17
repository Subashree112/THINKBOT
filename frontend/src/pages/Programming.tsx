import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, ArrowRight, CheckCircle2, Circle, MessageCircle, PenLine } from "lucide-react";
import CodeBlock from "../components/CodeBlock";
import PageHeader from "../components/PageHeader";
import { ProgressBar } from "../components/Charts";
import { Alert, ErrorState, Loading } from "../components/States";
import { errorMessage, useApi } from "../hooks/useApi";
import { api } from "../services/api";

export function ProgrammingHome() {
  const { data, error, loading, reload } = useApi(() => api.languages());
  if (loading) return <Loading />;
  if (error || !data) return <ErrorState message={error ?? "No data"} onRetry={reload} />;
  return (
    <>
      <PageHeader title="Programming Academy" subtitle="Choose a language. Each course has 10 lessons from beginner to intermediate." />
      <div className="grid cols-2">
        {data.map((l) => (
          <Link key={l.id} to={`/app/programming/${l.id}`} className="card">
            <div className="row between"><h2 style={{ margin: 0 }}>{l.title}</h2><span className="badge">{l.completed}/{l.total} done</span></div>
            <p className="muted">{l.description}</p>
            <ProgressBar percent={(l.completed / Math.max(1, l.total)) * 100} label={`${l.title} progress`} />
          </Link>
        ))}
      </div>
    </>
  );
}

export function LanguagePage() {
  const { language = "" } = useParams();
  const { data, error, loading, reload } = useApi(() => api.lessons(language), [language]);
  if (loading) return <Loading />;
  if (error || !data) return <ErrorState message={error ?? "No data"} onRetry={reload} />;
  const done = data.lessons.filter((l) => l.completed).length;
  return (
    <div className="stack">
      <Link to="/app/programming" className="btn btn-ghost btn-sm"><ArrowLeft size={16} /> All languages</Link>
      <PageHeader title={`${data.language.title} course`} subtitle={data.language.description} />
      <div className="card">
        <div className="row between"><strong>{done} of {data.lessons.length} lessons completed</strong></div>
        <ProgressBar percent={(done / Math.max(1, data.lessons.length)) * 100} label="Course progress" />
      </div>
      <ol className="list card" style={{ padding: "0 1.25rem" }}>
        {data.lessons.map((l) => (
          <li key={l.slug}>
            {l.completed ? <CheckCircle2 size={22} color="#B8AB38" aria-label="Completed" /> : <Circle size={22} aria-label="Not completed" />}
            <div style={{ flex: 1 }}>
              <Link to={`/app/programming/${language}/${l.slug}`}><strong>{l.position}. {l.title}</strong></Link>
              <div className="muted small">{l.summary}</div>
            </div>
            <span className={`badge ${l.level === "beginner" ? "" : "dark"}`}>{l.level}</span>
          </li>
        ))}
      </ol>
    </div>
  );
}

export function LessonPage() {
  const { language = "", slug = "" } = useParams();
  const { data, error, loading, reload } = useApi(() => api.lesson(language, slug), [language, slug]);
  const [picked, setPicked] = useState<number | null>(null);
  const [feedback, setFeedback] = useState<{ correct: boolean; text: string } | null>(null);
  const [completed, setCompleted] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  useEffect(() => { setPicked(null); setFeedback(null); setMsg(""); }, [language, slug]);
  useEffect(() => { if (data) setCompleted(data.completed); }, [data]);

  if (loading) return <Loading />;
  if (error || !data) return <ErrorState message={error ?? "Lesson not found"} onRetry={reload} />;

  async function check() {
    if (picked === null) return;
    setBusy(true); setMsg("");
    try {
      const r = await api.checkLesson(language, slug, picked);
      setFeedback({ correct: r.correct, text: r.explanation });
      if (r.completed) setCompleted(true);
    } catch (e) { setMsg(errorMessage(e)); } finally { setBusy(false); }
  }

  return (
    <div className="stack">
      <Link to={`/app/programming/${language}`} className="btn btn-ghost btn-sm"><ArrowLeft size={16} /> {data.language_title} course</Link>
      <PageHeader title={data.title} subtitle={`${data.language_title} - lesson ${data.position} of ${data.total_lessons} - ${data.level}`} action={
        <div className="row">
          {completed && <span className="badge gold"><CheckCircle2 size={14} /> Completed</span>}
          <Link className="btn btn-outline btn-sm" to={`/app/tutor?language=${language}&topic=${slug}`}><MessageCircle size={16} /> Ask the tutor</Link>
        </div>
      } />

      <section className="card"><h2>1. The concept</h2><p style={{ marginBottom: 0 }}>{data.concept}</p></section>

      <section className="card">
        <h2>2. A simple example</h2>
        <CodeBlock code={data.example_code} label={`${data.language_title} code`} />
        <CodeBlock code={data.example_output} label="Output" output />
      </section>

      <section className="card">
        <h2>3. The code explained</h2>
        <ol className="bullets">{data.code_explanation.map((c, i) => <li key={i}>{c}</li>)}</ol>
        <h3>Common mistakes</h3>
        <ul className="bullets" style={{ marginBottom: 0 }}>{data.common_mistakes.map((c, i) => <li key={i}>{c}</li>)}</ul>
      </section>

      <section className="card soft">
        <h2><PenLine size={20} style={{ verticalAlign: "-3px" }} /> 4. Practice task</h2>
        <p style={{ marginBottom: 0 }}>{data.practice_task}</p>
        <p className="hint" style={{ marginBottom: 0 }}>Try it in your own editor, then answer the check question below.</p>
      </section>

      <section className="card">
        <h2>5. Check your understanding</h2>
        <p><strong>{data.check.question}</strong></p>
        <div className="options" role="radiogroup" aria-label="Answer options">
          {data.check.options.map((o, i) => (
            <button key={i} role="radio" aria-checked={picked === i} className={`option ${picked === i ? "selected" : ""}`}
              onClick={() => { setPicked(i); setFeedback(null); }}>
              <span className="letter">{"ABCD"[i]}</span><span>{o}</span>
            </button>
          ))}
        </div>
        <div className="row mt">
          <button className="btn btn-primary" onClick={check} disabled={picked === null || busy}>{busy ? "Checking..." : "Check answer"}</button>
        </div>
        {msg && <div className="mt"><Alert>{msg}</Alert></div>}
        {feedback && <div className="mt"><Alert kind={feedback.correct ? "success" : "error"}>{feedback.correct ? "Correct! " : ""}{feedback.text}{feedback.correct ? " Lesson complete." : ""}</Alert></div>}
      </section>

      <div className="row between">
        {data.previous ? <Link className="btn btn-outline" to={`/app/programming/${language}/${data.previous}`}><ArrowLeft size={16} /> Previous</Link> : <span />}
        {data.next ? <Link className="btn btn-primary" to={`/app/programming/${language}/${data.next}`}>Next lesson <ArrowRight size={16} /></Link> : <Link className="btn btn-primary" to="/app/debugging">Try the Debugging Lab <ArrowRight size={16} /></Link>}
      </div>
    </div>
  );
}
