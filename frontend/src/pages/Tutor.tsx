import { useEffect, useRef, useState, type FormEvent } from "react";
import { useSearchParams } from "react-router-dom";
import { Info, Send } from "lucide-react";
import PageHeader from "../components/PageHeader";
import { Alert } from "../components/States";
import { errorMessage } from "../hooks/useApi";
import { api } from "../services/api";

interface Msg { who: "user" | "bot"; text: string }

const STARTERS = ["Explain percentages", "How does a for loop work in Python?", "I got an IndexError", "What is 15% of 240?", "What should I study next?"];

/** Renders ```code``` fences inside tutor replies. */
function Rich({ text }: { text: string }) {
  const parts = text.split("```");
  return <>{parts.map((p, i) => i % 2 === 1 ? <pre key={i} className="code">{p.replace(/^\n/, "")}</pre> : <span key={i}>{p.split(/\*\*(.+?)\*\*/g).map((s, j) => j % 2 ? <strong key={j}>{s}</strong> : s)}</span>)}</>;
}

export default function TutorPage() {
  const [params] = useSearchParams();
  const language = params.get("language");
  const topic = params.get("topic");
  const [messages, setMessages] = useState<Msg[]>([]);
  const [suggestions, setSuggestions] = useState<string[]>(STARTERS);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [disclaimer, setDisclaimer] = useState("I am ThinkBot's built-in rule-based tutor. I am not a live AI model.");
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api.tutorHistory().then((h) => {
      setDisclaimer(h.disclaimer);
      const past: Msg[] = h.items.slice(-6).flatMap((i) => [{ who: "user" as const, text: i.message }, { who: "bot" as const, text: i.reply }]);
      setMessages(past);
    }).catch(() => { /* history is optional */ });
  }, []);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" }); }, [messages, busy]);

  async function send(text: string) {
    const message = text.trim();
    if (!message || busy) return;
    setMessages((m) => [...m, { who: "user", text: message }]);
    setInput(""); setError(""); setBusy(true);
    try {
      const r = await api.askTutor(message, language, topic);
      setMessages((m) => [...m, { who: "bot", text: r.reply }]);
      setSuggestions(r.suggestions);
      setDisclaimer(r.disclaimer);
    } catch (e) { setError(errorMessage(e)); } finally { setBusy(false); }
  }

  function onSubmit(e: FormEvent) { e.preventDefault(); void send(input); }

  return (
    <>
      <PageHeader title="ThinkBot Tutor" subtitle="Ask about aptitude topics, programming ideas, error messages or simple calculations." />
      <Alert kind="info"><Info size={18} style={{ flex: "none" }} /> {disclaimer}</Alert>
      {(language || topic) && <p className="hint mt">Context from your last page: {[language, topic].filter(Boolean).join(" / ")}. Try asking "explain this".</p>}
      <section className="card mt" aria-label="Conversation">
        <div className="chat" role="log" aria-live="polite">
          {messages.length === 0 && <p className="muted">Say hello or pick a suggestion below to begin.</p>}
          {messages.map((m, i) => <div key={i} className={`msg ${m.who}`}>{m.who === "bot" ? <Rich text={m.text} /> : m.text}</div>)}
          {busy && <div className="msg bot muted">Thinking...</div>}
          <div ref={endRef} />
        </div>
        {error && <div className="mt"><Alert>{error}</Alert></div>}
        <div className="row mt" aria-label="Suggestions">
          {suggestions.map((s) => <button key={s} className="chip" onClick={() => void send(s)} disabled={busy}>{s}</button>)}
        </div>
        <form className="row mt" onSubmit={onSubmit} style={{ flexWrap: "nowrap" }}>
          <label htmlFor="tutor-input" className="sr-only">Your question</label>
          <input id="tutor-input" className="input" placeholder="Type your question or paste an error message..." value={input} maxLength={1000} onChange={(e) => setInput(e.target.value)} />
          <button className="btn btn-primary" disabled={busy || !input.trim()}><Send size={18} /> Send</button>
        </form>
      </section>
    </>
  );
}
