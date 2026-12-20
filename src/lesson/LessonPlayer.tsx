// Plays one lesson, one step at a time. Explain and code steps work here (#5);
// the tap-style steps arrive with #6 and are skippable placeholders until then.
import { useState } from 'react'
import type { CodeStep, ExplainStep, Lesson } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import type { RunInput, RunResult } from '../runner/protocol'
import './LessonPlayer.css'

export type PythonRunner = { run(input: RunInput): Promise<RunResult> }

type Props = {
  lesson: Lesson
  runner: PythonRunner
  record: (e: ProgressEvent) => void | Promise<void>
  onDone: () => void
  onExit: () => void
}

const newId = () => (globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random()}`)
const now = () => new Date().toISOString()

export function LessonPlayer({ lesson, runner, record, onDone, onExit }: Props) {
  const [index, setIndex] = useState(0)
  const step = lesson.steps[index]
  const last = index === lesson.steps.length - 1

  const next = () => {
    if (!last) return setIndex(index + 1)
    void record({ id: newId(), at: now(), type: 'lesson_completed', lessonId: lesson.id })
    onDone()
  }

  return (
    <main className="player">
      <header className="player__top">
        <button type="button" className="player__exit" onClick={onExit} aria-label="Leave lesson">
          ✕
        </button>
        <div
          className="player__bar"
          role="progressbar"
          aria-label={`Step ${index + 1} of ${lesson.steps.length}`}
          aria-valuemin={1}
          aria-valuemax={lesson.steps.length}
          aria-valuenow={index + 1}
        >
          <span style={{ width: `${((index + 1) / lesson.steps.length) * 100}%` }} />
        </div>
      </header>
      <h1 className="player__title">{lesson.title}</h1>
      {step.type === 'explain' ? (
        <Explain key={step.id} step={step} onNext={next} />
      ) : step.type === 'code' ? (
        <Code key={step.id} step={step} lessonId={lesson.id} runner={runner} record={record} onNext={next} last={last} />
      ) : (
        <section className="step">
          <p className="notice">This kind of practice step is coming soon.</p>
          <Dock onClick={next}>Skip for now</Dock>
        </section>
      )}
    </main>
  )
}

function Dock({ onClick, children, disabled }: { onClick: () => void; children: React.ReactNode; disabled?: boolean }) {
  return (
    <footer className="dock">
      <button type="button" className="primary" onClick={onClick} disabled={disabled}>
        {children}
      </button>
    </footer>
  )
}

function Explain({ step, onNext }: { step: ExplainStep; onNext: () => void }) {
  return (
    <section className="step">
      {/* body is trusted, authored HTML from our own content pipeline */}
      <div className="prose" dangerouslySetInnerHTML={{ __html: step.body }} />
      {step.example && (
        <figure className="terminal">
          <pre className="terminal__code">{step.example}</pre>
          {step.example_output && <pre className="terminal__out">{step.example_output.replace(/\n$/, '')}</pre>}
        </figure>
      )}
      <Dock onClick={onNext}>Continue</Dock>
    </section>
  )
}

type CodeProps = {
  step: CodeStep
  lessonId: string
  runner: PythonRunner
  record: Props['record']
  onNext: () => void
  last: boolean
}

function Code({ step, lessonId, runner, record, onNext, last }: CodeProps) {
  const [code, setCode] = useState(step.starter)
  const [result, setResult] = useState<RunResult | null>(null)
  const [running, setRunning] = useState(false)
  const [tries, setTries] = useState(0)
  const passed = result !== null && result.ok

  const check = async () => {
    setRunning(true)
    try {
      const r = await runner.run({ code, checks: step.checks, setup: step.setup ?? '' })
      setResult(r)
      await record({
        id: newId(), at: now(), type: 'step_answered', lessonId, stepId: step.id, kind: 'code', correct: r.ok, firstTry: tries === 0,
      })
      setTries((t) => t + 1)
    } catch (e) {
      const message = `Python didn't start, so your code wasn't checked. Check your connection and try again. (${e instanceof Error ? e.message : String(e)})`
      setResult({ ok: false, stdout: '', checks: [], error: { type: 'Python not ready', message, line: null, traceback: message } })
    } finally {
      setRunning(false)
    }
  }

  const failed = result?.checks.filter((c) => !c.passed) ?? []

  return (
    <section className="step">
      <div className="prose" dangerouslySetInnerHTML={{ __html: step.prompt }} />
      <label className="editor">
        <span className="editor__label">Your code</span>
        <textarea
          value={code}
          onChange={(e) => setCode(e.target.value)}
          spellCheck={false}
          autoCapitalize="off"
          autoCorrect="off"
          rows={Math.max(6, code.split('\n').length + 1)}
        />
      </label>
      {result && (
        <div className={`result ${passed ? 'is-pass' : 'is-fail'}`} role="status">
          <p className="result__head">
            {passed
              ? 'All checks passed.'
              : result.error
                ? `${result.error.type}${result.error.line ? ` on line ${result.error.line}` : ''}`
                : `${failed.length} check${failed.length === 1 ? '' : 's'} failed`}
          </p>
          {result.error && <pre className="result__trace">{result.error.message}</pre>}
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
      )}
      {passed ? (
        <Dock onClick={onNext}>{last ? 'Finish lesson' : 'Continue'}</Dock>
      ) : (
        <Dock onClick={check} disabled={running}>
          {running ? 'Running…' : 'Check'}
        </Dock>
      )}
    </section>
  )
}
