// Plays one lesson, one step at a time.
import { useRef, useState } from 'react'
import type { CodeStep, ExplainStep, Lesson, Step } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import type { RunInput, RunResult } from '../runner/protocol'
import { CodeEditor } from '../editor/CodeEditor'
import './LessonPlayer.css'
import { predictAnswer, tapFillAnswer } from './answers'
import { AnotherWay, Predict, Reorder, SpotBug, TapFill } from './TapSteps'

export type PythonRunner = { run(input: RunInput): Promise<RunResult> }

type Props = {
  lesson: Lesson
  runner: PythonRunner
  record: (e: ProgressEvent) => void | Promise<void>
  onDone: () => void
  onExit: () => void
  /** A test-out quiz: a missed question is not asked again. */
  quiz?: boolean
  /** When things happen, for the event log; the app passes its clock so days line up with the streak. */
  clock?: () => Date
}

const newId = () => (globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random()}`)

export function LessonPlayer({ lesson, runner, record, onDone, onExit, quiz = false, clock = () => new Date() }: Props) {
  const now = () => clock().toISOString()
  // A queue of step indexes: a missed tap step goes back on the end, so it comes up again later.
  const [queue, setQueue] = useState(() => lesson.steps.map((_, i) => i))
  const [pos, setPos] = useState(0)
  const [verdict, setVerdict] = useState<boolean | null>(null) // set once a tap step is checked
  const [missed, setMissed] = useState<Set<string>>(new Set())
  const step = lesson.steps[queue[pos]]
  const last = pos === queue.length - 1

  const next = async () => {
    setVerdict(null)
    if (!last) return setPos(pos + 1)
    // Leave only once the finish is saved, so closing the app right away can't lose it.
    await record({ id: newId(), at: now(), type: 'lesson_completed', lessonId: lesson.id })
    onDone()
  }

  const checked = (correct: boolean) => {
    setVerdict(correct)
    void record({
      id: newId(), at: now(), type: 'step_answered', lessonId: lesson.id, stepId: step.id, kind: 'tap', correct, firstTry: !missed.has(step.id),
    })
    if (!correct) {
      setMissed(new Set(missed).add(step.id))
      if (!quiz) setQueue([...queue, queue[pos]])
    }
  }

  const finishLabel = quiz ? 'Finish quiz' : 'Finish lesson'
  const locked = verdict !== null
  const key = `${step.id}@${pos}` // fresh state when a step comes back
  let body: React.ReactNode = null
  switch (step.type) {
    case 'explain':
      body = <Explain key={key} step={step} onNext={next} />
      break
    case 'code':
      body = (
        <Code key={key} step={step} lessonId={lesson.id} runner={runner} record={record} onNext={next} last={last} finishLabel={finishLabel} now={now} firstTry={!missed.has(step.id)} />
      )
      break
    case 'predict':
      body = <Predict key={key} step={step} locked={locked} onCheck={checked} />
      break
    case 'tap_fill':
      body = <TapFill key={key} step={step} locked={locked} onCheck={checked} />
      break
    case 'reorder':
      body = <Reorder key={key} step={step} locked={locked} onCheck={checked} runner={runner} />
      break
    case 'spot_bug':
      body = <SpotBug key={key} step={step} locked={locked} onCheck={checked} />
      break
    case 'another_way':
      body = <AnotherWay key={key} step={step} locked={locked} onCheck={checked} />
      break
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
          aria-label={`Step ${pos + 1} of ${queue.length}`}
          aria-valuemin={1}
          aria-valuemax={queue.length}
          aria-valuenow={pos + 1}
        >
          <span style={{ width: `${((pos + 1) / queue.length) * 100}%` }} />
        </div>
      </header>
      <h1 className="player__title">{lesson.title}</h1>
      <section className="step">
        {body}
        {locked && (
          <>
            <Feedback step={step} correct={verdict} quiz={quiz} />
            <Dock onClick={next}>{last ? finishLabel : 'Continue'}</Dock>
          </>
        )}
      </section>
    </main>
  )
}

function Feedback({ step, correct, quiz }: { step: Step; correct: boolean; quiz: boolean }) {
  let answer: React.ReactNode = null
  if (step.type === 'predict') answer = <pre className="feedback__code">{predictAnswer(step)}</pre>
  if (step.type === 'tap_fill') answer = <pre className="feedback__code">{tapFillAnswer(step)}</pre>
  if (step.type === 'reorder') answer = <pre className="feedback__code">{step.lines.join('\n')}</pre>
  if (step.type === 'another_way')
    answer = (
      <>
        <ul className="feedback__whys">
          {step.variants.map((v, i) => (
            <li key={i}>
              <code>{v.code}</code> {v.same ? 'is the same.' : 'is different.'} {v.why}
            </li>
          ))}
        </ul>
        <p className="feedback__when">{step.when_to_use}</p>
      </>
    )
  if (step.type === 'spot_bug')
    answer = (
      <>
        <p>Line {step.bug_line + 1} is the broken one. {step.explanation}</p>
        <pre className="feedback__code">{step.fixed_line}</pre>
      </>
    )
  return (
    <div className={`result ${correct ? 'is-pass' : 'is-fail'}`} role="status">
      <p className="result__head">{correct ? 'Correct!' : quiz ? 'Not quite.' : "Not quite. You'll see this one again before the end."}</p>
      {(!correct || step.type === 'spot_bug' || step.type === 'another_way') && answer && (
        <div className="feedback">
          {!correct && step.type !== 'spot_bug' && step.type !== 'another_way' && <p>The answer:</p>}
          {answer}
        </div>
      )}
    </div>
  )
}

function Dock({ onClick, children, disabled }: { onClick: () => unknown; children: React.ReactNode; disabled?: boolean }) {
  return (
    <footer className="dock">
      <button type="button" className="primary" onClick={onClick} disabled={disabled}>
        {children}
      </button>
    </footer>
  )
}

function Explain({ step, onNext }: { step: ExplainStep; onNext: () => unknown }) {
  return (
    <>
      {/* body is trusted, authored HTML from our own content pipeline */}
      <div className="prose" dangerouslySetInnerHTML={{ __html: step.body }} />
      {step.example && (
        <figure className="terminal">
          <pre className="terminal__code">{step.example}</pre>
          {step.example_output && <pre className="terminal__out">{step.example_output.replace(/\n$/, '')}</pre>}
        </figure>
      )}
      <Dock onClick={onNext}>Continue</Dock>
    </>
  )
}

type CodeProps = {
  step: CodeStep
  lessonId: string
  runner: PythonRunner
  record: Props['record']
  onNext: () => unknown
  last: boolean
  finishLabel: string
  now: () => string
  firstTry: boolean
}

function Code({ step, lessonId, runner, record, onNext, last, finishLabel, now, firstTry }: CodeProps) {
  const [code, setCode] = useState(step.starter)
  // The editor can report its last edit in the same tap as Check (Android applies input late), before
  // React re-renders, so Check reads the latest text from here rather than from this render's state.
  const latestCode = useRef(step.starter)
  const changed = (text: string) => {
    latestCode.current = text
    setCode(text)
  }
  const [result, setResult] = useState<RunResult | null>(null)
  const [running, setRunning] = useState(false)
  const [tries, setTries] = useState(0)
  const [hintsShown, setHintsShown] = useState(0)
  const [answerShown, setAnswerShown] = useState(false)
  const passed = result !== null && result.ok
  const help = answerShown ? 'answer' : hintsShown > 0 ? 'hint' : undefined
  const hintsLeft = step.hints.length - hintsShown

  const check = async () => {
    setRunning(true)
    try {
      const r = await runner.run({ code: latestCode.current, checks: step.checks, setup: step.setup ?? '' })
      setResult(r)
      await record({
        id: newId(), at: now(), type: 'step_answered', lessonId, stepId: step.id, kind: 'code', correct: r.ok, firstTry: firstTry && tries === 0,
        ...(help && { help }),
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
    <>
      <div className="prose" dangerouslySetInnerHTML={{ __html: step.prompt }} />
      <CodeEditor initial={step.starter} onChange={changed} onRun={() => !running && !passed && void check()} label="Your code" />
      {!passed && (hintsShown > 0 || answerShown) && (
        <div className="help">
          {hintsShown > 0 && (
            <ol className="help__hints" aria-label="Hints">
              {step.hints.slice(0, hintsShown).map((h) => (
                <li key={h}>{h}</li>
              ))}
            </ol>
          )}
          {answerShown && (
            <figure className="terminal help__answer">
              <figcaption>One answer. Type it in yourself, then press Check.</figcaption>
              <pre className="terminal__code">{step.solution.replace(/\n$/, '')}</pre>
            </figure>
          )}
        </div>
      )}
      {!passed && (hintsLeft > 0 || (tries > 0 && !answerShown)) && (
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
      {result && (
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
      )}
      {passed && step.alternatives.length > 0 && (
        <section className="alts" aria-labelledby={`${step.id}-alts`}>
          <h2 id={`${step.id}-alts`}>Other ways to write it</h2>
          <figure className="terminal">
            <figcaption>Yours</figcaption>
            <pre className="terminal__code">{code.trim()}</pre>
          </figure>
          {step.alternatives.map((a) => (
            <figure key={a} className="terminal">
              <pre className="terminal__code">{a.trim()}</pre>
            </figure>
          ))}
        </section>
      )}
      {passed ? (
        <Dock onClick={onNext}>{last ? finishLabel : 'Continue'}</Dock>
      ) : (
        <Dock onClick={check} disabled={running}>
          {running ? 'Running…' : 'Check'}
        </Dock>
      )}
    </>
  )
}
