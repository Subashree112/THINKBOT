export default function CodeBlock({ code, label, output }: { code: string; label?: string; output?: boolean }) {
  return (
    <>
      {label && <div className="code-label">{label}</div>}
      <pre className={`code ${output ? "output" : ""}`} tabIndex={0}><code>{code}</code></pre>
    </>
  );
}
