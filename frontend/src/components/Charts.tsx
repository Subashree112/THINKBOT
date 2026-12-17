export function ProgressBar({ percent, label }: { percent: number; label?: string }) {
  const p = Math.max(0, Math.min(100, percent));
  return (
    <div className="progress" role="progressbar" aria-valuenow={Math.round(p)} aria-valuemin={0} aria-valuemax={100} aria-label={label}>
      <span style={{ width: `${p}%` }} />
    </div>
  );
}

/** Circular progress indicator drawn with SVG. */
export function Ring({ percent, size = 120, label }: { percent: number; size?: number; label?: string }) {
  const p = Math.max(0, Math.min(100, percent));
  const stroke = 12;
  const r = (size - stroke) / 2;
  const c = 2 * Math.PI * r;
  return (
    <span className="ring" style={{ width: size, height: size }} role="img" aria-label={`${label ?? "Progress"}: ${Math.round(p)} percent`}>
      <svg width={size} height={size} style={{ transform: "rotate(-90deg)" }}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--sand)" strokeWidth={stroke} />
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--gold)" strokeWidth={stroke} strokeLinecap="round"
          strokeDasharray={c} strokeDashoffset={c * (1 - p / 100)} style={{ transition: "stroke-dashoffset .5s" }} />
      </svg>
      <span className="ring-text" style={{ fontSize: size / 4.2 }}>{Math.round(p)}%</span>
    </span>
  );
}

/** Horizontal bars: one row per item. */
export function BarList({ items }: { items: { label: string; value: number; detail?: string }[] }) {
  return (
    <div className="bars">
      {items.map((i) => (
        <div className="bar-row" key={i.label}>
          <span>{i.label}</span>
          <ProgressBar percent={i.value} label={i.label} />
          <strong>{i.detail ?? `${Math.round(i.value)}%`}</strong>
        </div>
      ))}
    </div>
  );
}

/** Vertical columns, for example one column per mock test. */
export function Columns({ items, dark }: { items: { label: string; value: number }[]; dark?: boolean }) {
  return (
    <div role="img" aria-label="Column chart">
      <div className="columns">
        {items.map((i, idx) => (
          <div className="col" key={idx}>
            <span className="val">{Math.round(i.value)}%</span>
            <div className={`bar ${dark ? "dark" : ""}`} style={{ height: `${Math.max(2, i.value)}%` }} />
          </div>
        ))}
      </div>
      <div className="col-labels">{items.map((i, idx) => <span key={idx}>{i.label}</span>)}</div>
    </div>
  );
}
