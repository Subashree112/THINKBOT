import { useEffect, useState, type KeyboardEvent } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, Check, Eye, Lightbulb, RotateCcw, Send, ShieldCheck, X } from "lucide-react";
import CodeBlock from "../components/CodeBlock";
import PageHeader from "../components/PageHeader";
import { Alert, ErrorState, Loading } from "../components/States";
import { errorMessage, useApi } from "../hooks/useApi";
import { api } from "../services/api";
import type { DebugResult } from "../services/types";

const LANGS = [["", "All"], ["python", "Python"], ["java", "Java"], ["c", "C"], ["cpp", "C++"]];

export function DebugHome() {
  const [lang, setLang] = useState("");
  const { data, error, loading, reload } = useApi(() => api.debugList(lang || undefined), [lang]);
  return (
    <>
      <PageHeader title="Debugging Lab" subtitle="Each program has a bug. Spot it, fix it and learn why it happened." />
      <Alert kind="info"><ShieldCheck size={18} style={{ flex: "none" }} /> For safety, ThinkBot never runs your code. Your fix is compared with the expected fix by simple text rules, so write the fix in the same style as the original program.</Alert>
      <div className="tabs mt" role="tablist">
        {LANGS.map(([id, label]) => <button key={id} role="tab" aria-selected={lang === id} className={`tab ${lang === id ? "active" : ""}`} onClick={() => setLang(id)}>{label}</button>)}
      </div>
      {loading ? <Loading /> : error || !data ? <ErrorState message={error ?? "No data"} onRetry={reload} /> : (
        <div className="grid cols-3">
          {data.map((e) => (
            <Link key={e.id} to={`/app/debugging/${e.id}`} className="card">
              <div className="row between"><span className="badge dark">{e.language_title}</span><span className="badge">{e.difficulty}</span></div>
              <h3 style={{ marginTop: ".6rem" }}>{e.title}</h3>
              <span className={`badge ${e.solved ? "gold" : ""}`}>{e.solved ? "Fixed" : e.attempted ? "Attempted" : "New"}</span>
            </Link>
          ))}
        </div>
      )}
    </>
  );
}

export function DebugExercisePage() {
  const { id } = useParams();
  const exId = Number(id);
  const { data, error, loading, reload } = useApi(() => api.debugExercise(exId), [exId]);
  const [code, setCode] = useState("");
  const [identified, setIdentified] = useState<number | null>(null);
  const [result, setResult] = useState<DebugResult | null>(null);
  const [showHint, setShowHint] = useState(false);
  const [solution, setSolution] = useState<{ explanation: string; fixed_code: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [attempted, setAttempted] = useState(false);

  useEffect(() => {
    if (data) { setCode(data.buggy_code); setAttempted(data.has_attempted); }
    setIdentified(null); setResult(null); setShowHint(false); setSolution(null); setMsg("");
  }, [data]);

  if (loading) return <Loading />;
  if (error || !data) return <ErrorState message={error ?? "Exercise not found"} onRetry={reload} />;

  async function submit() {
    setBusy(true); setMsg("");
    try {
      const r = await api.debugSubmit(exId, code, identified);
      setResult(r); setAttempted(true);
    } catch (e) { setMsg(errorMessage(e)); } finally { setBusy(false); }
  }

  async function reveal() {
    setMsg("");
    try { setSolution(await api.debugSolution(exId)); } catch (e) { setMsg(errorMessage(e)); }
  }

  // Let Tab insert spaces inside the editor instead of leaving the box.
  function onKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Tab" && !e.shiftKey) {
      e.preventDefault();
      const t = e.currentTarget;
      const start = t.selectionStart;
      const next = code.slice(0, start) + "    " + code.slice(t.selectionEnd);
      setCode(next);
      requestAnimationFrame(() => { t.selectionStart = t.selectionEnd = start + 4; });
    }
  }

  return (
    <div className="stack">
      <Link to="/app/debugging" className="btn btn-ghost btn-sm"><ArrowLeft size={16} /> All exercises</Link>
      <PageHeader title={data.title} subtitle={`${data.language_title} - ${data.difficulty}`} />
      <section className="card"><h2>The problem</h2><p style={{ marginBottom: 0 }}>{data.description}</p></section>

      <section className="card">
        <h2>1. Identify the error</h2>
        <p><strong>{data.identify.question}</strong></p>
        <div className="options" role="radiogroup">
          {data.identify.options.map((o, i) => (
            <button key={i} role="radio" aria-checked={identified === i} className={`option ${identified === i ? "selected" : ""}`} onClick={() => setIdentified(i)}>
              <span className="letter">{"ABCD"[i]}</span><span>{o}</span>
            </button>
          ))}
        </div>
      </section>

      <section className="card">
        <h2>2. Edit the code</h2>
        <label htmlFor="editor" className="sr-only">Code editor</label>
        <textarea id="editor" className="editor" spellCheck={false} value={code} onChange={(e) => setCode(e.target.value)} onKeyDown={onKey} rows={Math.min(24, Math.max(10, code.split("\n").length + 2))} />
        <div className="row mt">
          <button className="btn btn-primary" onClick={submit} disabled={busy || !code.trim()}><Send size={18} /> {busy ? "Checking..." : "Submit fix"}</button>
          <button className="btn btn-outline" onClick={() => setShowHint(!showHint)}><Lightbulb size={18} /> {showHint ? "Hide hint" : "Show hint"}</button>
          <button className="btn btn-ghost" onClick={() => { setCode(data.buggy_code); setResult(null); }}><RotateCcw size={18} /> Reset code</button>
        </div>
        {showHint && <div className="mt"><Alert kind="info"><Lightbulb size={18} style={{ flex: "none" }} /> {data.hint}</Alert></div>}
        {msg && <div className="mt"><Alert>{msg}</Alert></div>}
      </section>

      {result && (
        <section className="card" aria-live="polite">
          <h2>{result.is_correct ? <><Check size={22} style={{ verticalAlign: "-4px" }} /> Fixed!</> : <><X size={22} style={{ verticalAlign: "-4px" }} /> Not fixed yet</>}</h2>
          <Alert kind={result.is_correct ? "success" : "error"}>{result.feedback}</Alert>
          {result.identified_correct !== null && (
            <p className="mt">{result.identified_correct ? "You identified the type of error correctly." : "The type of error you picked was not right. Read the explanation to see why."}</p>
          )}
          <p className="hint">{result.note}</p>
          {result.is_correct && result.explanation && (<><div className="explain"><strong>Why it happened: </strong>{result.explanation}</div><CodeBlock code={result.fixed_code ?? ""} label="One correct version" /></>)}
        </section>
      )}

      {!(result?.is_correct) && (
        <section className="card soft">
          <div className="row between">
            <div><strong>Stuck?</strong><br /><span className="muted small">{attempted ? "You can view the solution now." : "The solution unlocks after your first attempt."}</span></div>
            <button className="btn btn-outline" onClick={reveal} disabled={!attempted}><Eye size={18} /> View solution</button>
          </div>
          {solution && (<div className="mt"><div className="explain"><strong>Explanation: </strong>{solution.explanation}</div><CodeBlock code={solution.fixed_code} label="Correct version" /></div>)}
        </section>
      )}
    </div>
  );
}
