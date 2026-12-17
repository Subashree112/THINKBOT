import { Link } from "react-router-dom";
import { ArrowRight, Bug, Calculator, CheckCircle2, Code2, MessageCircle, Timer, BarChart3, ShieldCheck, Target, Wallet } from "lucide-react";

const FEATURES = [
  { icon: Calculator, title: "Aptitude Academy", text: "26 topics across Quantitative, Logical and Verbal ability, each with notes, solved examples and practice quizzes." },
  { icon: Code2, title: "Programming Academy", text: "Python, Java, C and C++ taught from beginner to intermediate in short, interactive lessons." },
  { icon: Bug, title: "Debugging Lab", text: "Find the bug, fix the code and learn why it broke. Exercises in all four languages." },
  { icon: MessageCircle, title: "Personal Tutor", text: "Ask about a topic or paste an error message. Honest, rule-based help that works with no AI key." },
  { icon: Timer, title: "Placement Mock Tests", text: "Timed, randomised tests across four sections with a full review at the end." },
  { icon: BarChart3, title: "Real Progress Tracking", text: "Accuracy, topic-wise strength, lesson completion and test history, built from your own attempts." },
];

const STEPS = [
  { title: "Learn", text: "Read a short, beginner-friendly lesson with worked examples." },
  { title: "Practise", text: "Answer questions and get instant feedback with explanations." },
  { title: "Debug", text: "Fix broken programs to sharpen your problem-solving." },
  { title: "Improve", text: "Follow your analytics, revisit weak topics and take mock tests." },
];

const WHY = [
  { icon: Wallet, title: "Free to start", text: "No subscription and no paid API needed." },
  { icon: Target, title: "Built for placements", text: "Topics match what campus recruiters actually test." },
  { icon: ShieldCheck, title: "Private by design", text: "Your progress belongs to your account only." },
];

export default function Landing() {
  return (
    <main>
      <section className="hero">
        <div className="wrap hero-grid">
          <div>
            <p className="tag">Learn. Practise. Debug. Improve.</p>
            <h1>Your personal companion for placement preparation.</h1>
            <p style={{ fontSize: "1.1rem", maxWidth: 560 }}>
              ThinkBot helps college students build aptitude, learn programming, fix real bugs and track their improvement, all in one place.
            </p>
            <div className="row" style={{ marginTop: "1.4rem" }}>
              <Link to="/register" className="btn btn-secondary">Start learning free <ArrowRight size={18} /></Link>
              <Link to="/login" className="btn btn-outline" style={{ color: "var(--sand)", borderColor: "var(--sand)" }}>I already have an account</Link>
            </div>
          </div>
          <div className="hero-panel" aria-hidden="true">
            <div className="chat-bubble me">What is 15% of 240?</div>
            <div className="chat-bubble bot">15% of 240 = (15 / 100) x 240 = 36. Want a practice quiz on Percentages?</div>
            <div className="chat-bubble me">I got IndexError in my loop</div>
            <div className="chat-bubble bot">Check the loop condition: use i &lt; length, not i &lt;= length.</div>
          </div>
        </div>
      </section>

      <section className="block" id="features">
        <div className="wrap">
          <h2 className="center">Everything you need in one platform</h2>
          <p className="center muted mb">Seven connected modules, one account, one progress record.</p>
          <div className="grid cols-3w">
            {FEATURES.map(({ icon: Icon, title, text }) => (
              <article className="card feature" key={title}>
                <div className="icon"><Icon size={24} /></div>
                <h3>{title}</h3>
                <p className="muted" style={{ marginBottom: 0 }}>{text}</p>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="block alt" id="how">
        <div className="wrap">
          <h2 className="center mb">How ThinkBot works</h2>
          <div className="grid cols-4">
            {STEPS.map((s, i) => (
              <div className="card" key={s.title}>
                <div className="step-num">{i + 1}</div>
                <h3>{s.title}</h3>
                <p className="muted" style={{ marginBottom: 0 }}>{s.text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="block" id="why">
        <div className="wrap">
          <h2 className="center mb">Why students choose ThinkBot</h2>
          <div className="grid cols-3">
            {WHY.map(({ icon: Icon, title, text }) => (
              <div className="row" key={title} style={{ alignItems: "flex-start", flexWrap: "nowrap" }}>
                <span className="badge gold" style={{ padding: ".5rem" }}><Icon size={22} /></span>
                <div><h3 style={{ marginBottom: ".2rem" }}>{title}</h3><p className="muted">{text}</p></div>
              </div>
            ))}
          </div>
          <div className="card accent center mt" style={{ padding: "2rem 1rem" }}>
            <h2>Ready to begin?</h2>
            <p>Create your free account and take your first quiz in under two minutes.</p>
            <Link to="/register" className="btn btn-secondary"><CheckCircle2 size={18} /> Create my account</Link>
          </div>
        </div>
      </section>
    </main>
  );
}
