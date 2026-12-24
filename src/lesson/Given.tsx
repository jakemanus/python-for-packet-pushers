// Everything a question relies on but doesn't show in its own code: starting values, files, sample data,
// and the Python rules it uses. Questions also turn up alone in review and quizzes, so they carry this with them.

/** CLI tables line up by spaces, so they scroll sideways instead of wrapping. */
const isTable = (text: string) => text.includes('\n') && /\S {2,}\S/.test(text)

export function Given({ step }: { step: { note?: string; given?: Record<string, string> } }) {
  return (
    <>
      {Object.entries(step.given ?? {}).map(([label, text]) => (
        <figure key={label} className={`terminal${isTable(text) ? ' terminal--table' : ''}`} aria-label={label}>
          <figcaption>{label}</figcaption>
          <pre className="terminal__code">{text.replace(/\n$/, '')}</pre>
        </figure>
      ))}
      {step.note && (
        <aside className="note" aria-label="Good to know">
          <p className="note__head">Good to know</p>
          {/* trusted, authored HTML from our own content pipeline */}
          <div className="prose" dangerouslySetInnerHTML={{ __html: step.note }} />
        </aside>
      )}
    </>
  )
}
