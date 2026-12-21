// Shared by lesson code steps and labs: what Python said about a run, and the big button at the bottom.
import type { RunResult } from '../runner/protocol'

export function RunResultView({ result }: { result: RunResult }) {
  const passed = result.ok
  const failed = result.checks.filter((c) => !c.passed)
  return (
    <div className={`result ${passed ? 'is-pass' : 'is-fail'}`} role="status">
      <p className="result__head">
        {passed
          ? 'All checks passed.'
          : result.error
            ? `${result.error.type}${result.error.line ? ` on line ${result.error.line}` : ''}`
            : `${failed.length} check${failed.length === 1 ? '' : 's'} failed`}
      </p>
      {result.error && (
        <>
          <p className="result__msg">{result.error.message}</p>
          {result.error.traceback !== result.error.message && (
            <pre className="result__trace" aria-label="Full traceback">{result.error.traceback}</pre>
          )}
        </>
      )}
      {failed.length > 0 && (
        <ul className="result__checks">
          {failed.map((c) => (
            <li key={c.name}>
              <strong>{c.name}</strong>
              <span>
                got {c.got}, expected {c.expected}
              </span>
            </li>
          ))}
        </ul>
      )}
      {result.stdout && (
        <figure className="terminal">
          <figcaption>Printed</figcaption>
          <pre className="terminal__out">{result.stdout.replace(/\n$/, '')}</pre>
        </figure>
      )}
    </div>
  )
}

export function Dock({ onClick, children, disabled }: { onClick: () => unknown; children: React.ReactNode; disabled?: boolean }) {
  return (
    <footer className="dock">
      <button type="button" className="primary" onClick={onClick} disabled={disabled}>
        {children}
      </button>
    </footer>
  )
}
