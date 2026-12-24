// The keyboard-free step types: predict, tap-fill, reorder, spot-the-bug and another-way.
// Each one collects an answer, grades it on Check, then shows the right answer while locked.
import { useMemo, useState } from 'react'
import type { AnotherWayStep, PredictStep, ReorderStep, SpotBugStep, TapFillStep } from '../course/course'
import { pieces } from './answers'
import { Given } from './Given'
import type { PythonRunner } from './LessonPlayer'

type StepProps<S> = { step: S; locked: boolean; onCheck: (correct: boolean) => void }

export function CheckDock({ disabled, busy, onClick }: { disabled: boolean; busy?: boolean; onClick: () => void }) {
  return (
    <footer className="dock">
      <button type="button" className="primary" disabled={disabled || busy} onClick={onClick}>
        {busy ? 'Checking…' : 'Check'}
      </button>
    </footer>
  )
}

export function Predict({ step, locked, onCheck }: StepProps<PredictStep>) {
  const [pick, setPick] = useState<number | null>(null)
  return (
    <>
      <p className="prompt">{step.prompt}</p>
      <Given step={step} />
      <pre className="codeblock">{step.code}</pre>
      <div className="options" role="group" aria-label="Answers">
        {step.options.map((o, i) => (
          <button
            key={i}
            type="button"
            className={`option${pick === i ? ' is-picked' : ''}${locked && i === step.answer ? ' is-right' : ''}`}
            aria-pressed={pick === i}
            disabled={locked}
            onClick={() => setPick(i)}
          >
            {o}
          </button>
        ))}
      </div>
      {!locked && <CheckDock disabled={pick === null} onClick={() => onCheck(pick === step.answer)} />}
    </>
  )
}

export function TapFill({ step, locked, onCheck }: StepProps<TapFillStep>) {
  const parts = useMemo(() => pieces(step.code), [step.code])
  const [filled, setFilled] = useState<(number | null)[]>(() => step.answer.map(() => null)) // token index per blank
  const used = new Set(filled.filter((f): f is number => f !== null))
  const place = (token: number) => {
    const slot = filled.indexOf(null)
    if (slot >= 0) setFilled(filled.map((f, i) => (i === slot ? token : f)))
  }
  const clear = (slot: number) => setFilled(filled.map((f, i) => (i === slot ? null : f)))
  const shown = locked ? step.answer : filled.map((f) => (f === null ? null : step.tokens[f]))

  return (
    <>
      <p className="prompt">{step.prompt}</p>
      <Given step={step} />
      <pre className="codeblock" role="group" aria-label="Code with blanks">
        {parts.map((p, i) =>
          typeof p === 'string' ? (
            <span key={i}>{p}</span>
          ) : (
            <button
              key={i}
              type="button"
              className={`blank${shown[p] ? ' is-filled' : ''}`}
              aria-label={`Blank ${p}: ${shown[p] ?? 'empty'}`}
              disabled={locked || filled[p] === null}
              onClick={() => clear(p)}
            >
              {shown[p] ?? ' '}
            </button>
          ),
        )}
      </pre>
      {!locked && (
        <>
          <div className="tokens" role="group" aria-label="Pieces">
            {step.tokens.map((t, i) => (
              <button key={i} type="button" className="token" disabled={used.has(i)} onClick={() => place(i)}>
                {t}
              </button>
            ))}
          </div>
          <CheckDock
            disabled={filled.includes(null)}
            onClick={() => onCheck(filled.every((f, i) => f !== null && step.tokens[f] === step.answer[i]))}
          />
        </>
      )}
    </>
  )
}

/** Same shuffle every time for a step, and never the answer itself. */
function scramble(lines: string[], seed: string): number[] {
  let h = 2166136261
  for (const c of seed) h = Math.imul(h ^ c.charCodeAt(0), 16777619)
  const order = lines.map((_, i) => i)
  for (let i = order.length - 1; i > 0; i--) {
    h = Math.imul(h ^ (h >>> 15), 2246822507) >>> 0
    const j = h % (i + 1)
    ;[order[i], order[j]] = [order[j], order[i]]
  }
  if (order.every((v, i) => v === i) && order.length > 1) order.push(order.shift()!)
  return order
}

export function Reorder({ step, locked, onCheck, runner }: StepProps<ReorderStep> & { runner: PythonRunner }) {
  const pool = useMemo(() => scramble(step.lines, step.id), [step.lines, step.id])
  const [built, setBuilt] = useState<number[]>([])
  const [busy, setBusy] = useState(false)
  const [unchecked, setUnchecked] = useState<string | null>(null) // why Python couldn't judge this order
  const shown = locked ? step.lines.map((_, i) => i) : built

  const check = async () => {
    if (built.every((v, i) => v === i)) return onCheck(true)
    // Another order can still be right (two independent assignments, say): it is if Python agrees.
    setBusy(true)
    setUnchecked(null)
    try {
      const setup = step.setup ?? ''
      const [mine, ref] = await Promise.all([
        runner.run({ code: built.map((i) => step.lines[i]).join('\n'), checks: '', setup }),
        runner.run({ code: step.lines.join('\n'), checks: '', setup }),
      ])
      onCheck(mine.ok && !mine.error && mine.stdout === ref.stdout)
    } catch (e) {
      setUnchecked(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <p className="prompt">{step.prompt}</p>
      <Given step={step} />
      <ol className="built" aria-label="Your program">
        {shown.map((li) => (
          <li key={li}>
            <button type="button" className="line" disabled={locked} onClick={() => setBuilt(built.filter((b) => b !== li))}>
              {step.lines[li]}
            </button>
          </li>
        ))}
        {!locked && built.length < step.lines.length && <li className="built__next">Tap a line below</li>}
      </ol>
      {!locked && (
        <>
          <div className="pool" role="group" aria-label="Lines">
            {pool
              .filter((li) => !built.includes(li))
              .map((li) => (
                <button key={li} type="button" className="line" onClick={() => setBuilt([...built, li])}>
                  {step.lines[li]}
                </button>
              ))}
          </div>
          {unchecked && (
            <p role="alert" className="notice">
              Python didn't start, so your answer wasn't checked. Check your connection and try again. ({unchecked})
            </p>
          )}
          <CheckDock disabled={built.length < step.lines.length} busy={busy} onClick={check} />
        </>
      )}
    </>
  )
}

export function SpotBug({ step, locked, onCheck }: StepProps<SpotBugStep>) {
  const [pick, setPick] = useState<number | null>(null)
  const lines = step.code.split('\n')
  return (
    <>
      <p className="prompt">{step.prompt}</p>
      <Given step={step} />
      <div className="codeblock codeblock--lines" role="group" aria-label="Code">
        {lines.map((l, i) => (
          <button
            key={i}
            type="button"
            className={`codeline${pick === i ? ' is-picked' : ''}${locked && i === step.bug_line ? ' is-bug' : ''}`}
            aria-pressed={pick === i}
            aria-label={`Line ${i + 1}: ${l}`}
            disabled={locked}
            onClick={() => setPick(i)}
          >
            <span className="codeline__n" aria-hidden="true">{i + 1}</span>
            <span>{l}</span>
          </button>
        ))}
      </div>
      {!locked && <CheckDock disabled={pick === null} onClick={() => onCheck(pick === step.bug_line)} />}
    </>
  )
}

export function AnotherWay({ step, locked, onCheck }: StepProps<AnotherWayStep>) {
  const [calls, setCalls] = useState<(boolean | null)[]>(() => step.variants.map(() => null)) // true = same
  const set = (i: number, same: boolean) => setCalls(calls.map((c, j) => (j === i ? same : c)))
  return (
    <>
      <p className="prompt">{step.prompt}</p>
      <Given step={step} />
      <figure className="terminal">
        <figcaption>Compare with this</figcaption>
        <pre className="terminal__code">{step.reference}</pre>
        {step.result && <pre className="terminal__out">{step.result}</pre>}
      </figure>
      <p className="variants__rule">
        Pick Same if {step.target} ends up equal to that. Text never equals a number. Pick Different for anything else, including code that crashes.
      </p>
      <ul className="variants">
        {step.variants.map((v, i) => (
          <li key={i} className="variant" role="group" aria-label={v.code}>
            <pre className="variant__code">{v.code}</pre>
            <div className="variant__calls">
              {([true, false] as const).map((same) => (
                <button
                  key={String(same)}
                  type="button"
                  className={`chip${calls[i] === same ? ' is-picked' : ''}${locked && v.same === same ? ' is-right' : ''}`}
                  aria-pressed={calls[i] === same}
                  disabled={locked}
                  onClick={() => set(i, same)}
                >
                  {same ? `Same ${step.target}` : 'Different'}
                </button>
              ))}
            </div>
          </li>
        ))}
      </ul>
      {!locked && <CheckDock disabled={calls.includes(null)} onClick={() => onCheck(calls.every((c, i) => c === step.variants[i].same))} />}
    </>
  )
}
