import type { ReactNode } from "react";
import { AlertTriangle, Inbox, RefreshCw } from "lucide-react";

export function Loading({ label = "Loading..." }: { label?: string }) {
  return (
    <div className="state" role="status" aria-live="polite">
      <div className="spinner" />
      <p className="muted" style={{ marginTop: ".8rem" }}>{label}</p>
    </div>
  );
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="state" role="alert">
      <div className="icon"><AlertTriangle size={30} /></div>
      <h3>Something went wrong</h3>
      <p className="muted">{message}</p>
      {onRetry && <button className="btn btn-primary" onClick={onRetry}><RefreshCw size={16} /> Try again</button>}
    </div>
  );
}

export function EmptyState({ title, text, action }: { title: string; text: string; action?: ReactNode }) {
  return (
    <div className="state">
      <div className="icon"><Inbox size={30} /></div>
      <h3>{title}</h3>
      <p className="muted">{text}</p>
      {action}
    </div>
  );
}

export function Alert({ kind = "error", children }: { kind?: "error" | "success" | "info"; children: ReactNode }) {
  return <div className={`alert ${kind === "error" ? "" : kind}`} role={kind === "error" ? "alert" : "status"}>{children}</div>;
}
