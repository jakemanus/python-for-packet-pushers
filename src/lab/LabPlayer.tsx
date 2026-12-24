// A boss lab, or the daily incident ticket: a real task with files. Read the brief and the files, write the code, run the checks.
import { useRef, useState } from 'react'
import type { Lab } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import type { PythonRunner } from '../lesson/LessonPlayer'
import type { RunResult } from '../runner/protocol'
import { CodeEditor } from '../editor/CodeEditor'
import { Dock, RunResultView } from '../lesson/RunResultView'
import '../lesson/LessonPlayer.css'
import './LabPlayer.css'

type Props = {
  lab: Lab
  runner: PythonRunner
  record: (e: ProgressEvent) => void | Promise<void>
  onDone: () => void
  onExit: () => void
  clock?: () => Date
  /** Set for the daily incident ticket: the local day it belongs to. */
  ticketDay?: string
}

const newId = () => (globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random()}`)

export function LabPlayer({ lab, runner, record, onDone, onExit, clock = () => new Date(), ticketDay }: Props) {
  // Read at Run time, not from this render's state: Android can report the last edit in the same tap.
  const latestCode = useRef(lab.starter)
  const [result, setResult] = useState<RunResult | null>(null)
  const [running, setRunning] = useState(false)
  const [tries, setTries] = useState(0)
  const [hintsShown, setHintsShown] = useState(0)
  const [answerShown, setAnswerShown] = useState(false)
  const cleared = result?.ok === true
  const hintsLeft = lab.hints.length - hintsShown
  const names = Object.keys(lab.files)

  const runChecks = async () => {
    setRunning(true)
    try {
      const r = await runner.run({ code: latestCode.current, checks: lab.checks, files: lab.files })
      setResult(r)
      setTries((t) => t + 1)
      if (r.ok) {
        const base = { id: newId(), at: clock().toISOString(), ...(answerShown && { help: 'answer' as const }) }
        await record(
          ticketDay
            ? { ...base, type: 'incident_completed', incidentId: lab.id, day: ticketDay }
            : { ...base, type: 'lab_completed', labId: lab.id },
        )
      }
    } catch (e) {
      const message = `Python didn't start, so your code wasn't checked. Check your connection and try again. (${e instanceof Error ? e.message : String(e)})`
      setResult({ ok: false, stdout: '', checks: [], error: { type: 'Python not ready', message, line: null, traceback: message } })
    } finally {
      setRunning(false)
    }
  }

  return (
    <main className="player lab">
      <header className="player__top">
        <button type="button" className="player__exit" onClick={onExit} aria-label={ticketDay ? 'Leave ticket' : 'Leave lab'}>
          ✕
        </button>
        <p className="lab__kind">{ticketDay ? 'Incident ticket' : 'Boss lab'}</p>
      </header>
      <h1 className="player__title">{lab.title}</h1>
      <section className="step">
        <div className="prose" dangerouslySetInnerHTML={{ __html: lab.prompt }} />
        {names.length > 0 && (
          <div className="lab__files" aria-label="Files">
            {names.map((name, i) => (
              <details key={name} className="lab__file" open={i === 0}>
                <summary>{name}</summary>
                <pre>{lab.files[name].replace(/\n$/, '')}</pre>
              </details>
            ))}
          </div>
        )}
        <CodeEditor
          initial={lab.starter}
          onChange={(text) => (latestCode.current = text)}
          onRun={() => !running && !cleared && void runChecks()}
          label="Your code"
        />
        {!cleared && (hintsShown > 0 || answerShown) && (
          <div className="help">
            {hintsShown > 0 && (
              <ol className="help__hints" aria-label="Hints">
                {lab.hints.slice(0, hintsShown).map((h) => (
                  <li key={h} dangerouslySetInnerHTML={{ __html: h }} />
                ))}
              </ol>
            )}
            {answerShown && (
              <figure className="terminal help__answer">
                <figcaption>One answer. Work through it, type your own version, then run the checks.</figcaption>
                <pre className="terminal__code">{lab.solution.replace(/\n$/, '')}</pre>
              </figure>
            )}
          </div>
        )}
        {!cleared && (hintsLeft > 0 || (tries > 0 && !answerShown)) && (
          <div className="help__actions">
            {hintsLeft > 0 && !answerShown && (
              <button type="button" className="secondary" onClick={() => setHintsShown(hintsShown + 1)}>
                Hint ({hintsLeft} left)
              </button>
            )}
            {tries > 0 && !answerShown && (
              <button type="button" className="secondary" onClick={() => setAnswerShown(true)}>
                Show answer
              </button>
            )}
          </div>
        )}
        {cleared && <p className="lab__cleared">{ticketDay ? 'Ticket closed' : 'Lab cleared'}. Every check passed against the real files.</p>}
        {result && <RunResultView result={result} />}
        {cleared ? (
          <Dock onClick={onDone}>Back to the map</Dock>
        ) : (
          <Dock onClick={runChecks} disabled={running}>
            {running ? 'Running…' : 'Run checks'}
          </Dock>
        )}
      </section>
    </main>
  )
}
