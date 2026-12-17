interface Props { size?: number; light?: boolean; showTagline?: boolean }

/** ThinkBot wordmark: a friendly robot face plus the name. Uses only the brand colours. */
export default function Logo({ size = 36, light = false, showTagline = false }: Props) {
  const word = light ? "var(--sand)" : "var(--burgundy)";
  return (
    <span style={{ display: "inline-flex", alignItems: "center", gap: ".6rem" }}>
      <svg width={size} height={size} viewBox="0 0 64 64" role="img" aria-label="ThinkBot logo">
        <rect width="64" height="64" rx="16" fill={light ? "var(--sand)" : "var(--burgundy)"} />
        <path d="M32 10v7" stroke="#B8AB38" strokeWidth="4" strokeLinecap="round" />
        <circle cx="32" cy="9" r="4" fill="#B8AB38" />
        <rect x="12" y="19" width="40" height="32" rx="10" fill={light ? "var(--burgundy)" : "var(--sand)"} />
        <circle cx="24" cy="33" r="4.5" fill={light ? "var(--sand)" : "var(--burgundy)"} />
        <circle cx="40" cy="33" r="4.5" fill={light ? "var(--sand)" : "var(--burgundy)"} />
        <path d="M24 43h16" stroke={light ? "var(--sand)" : "var(--burgundy)"} strokeWidth="3.5" strokeLinecap="round" />
      </svg>
      <span style={{ display: "flex", flexDirection: "column", lineHeight: 1.05 }}>
        <span style={{ fontFamily: "var(--font-head)", fontWeight: 800, fontSize: size * 0.6, color: word }}>
          Think<span style={{ color: light ? "var(--gold)" : "var(--burgundy)", fontStyle: "italic" }}>Bot</span>
        </span>
        {showTagline && <span style={{ fontSize: ".68rem", color: word, opacity: 0.85 }}>Learn. Practise. Debug. Improve.</span>}
      </span>
    </span>
  );
}
