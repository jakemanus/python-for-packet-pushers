// My lessons: write a lesson, check it with real Python, play it, and take it away as a Python file.
import { useCallback, useEffect, useRef, useState } from 'react'
import type { Lesson } from '../course/course'
import { LessonPlayer, type PythonRunner } from '../lesson/LessonPlayer'
import './Author.css'
import { StepForm } from './StepForm'
import { type Problem, checkLesson } from './checker'
import { type FieldValue, type LessonDraft, type StepDraft, type StepType, addStep, moveStep, newLesson, newStep } from './drafts'
import { STEP_TYPES } from './fields'

type Props = {
  lessons: LessonDraft[]
  runner: PythonRunner
  /** `at` is when the edit was made, if that wasn't now. */
  save: (lesson: LessonDraft, at?: string) => Promise<void>
  remove: (lessonId: string) => Promise<void>
  saveFile: (name: string, text: string) => void
  onBack: () => void
}

// Edits go here on every keystroke, and into the event log when the author leaves the lesson, so the log
// gets a few saves rather than thousands and a crash still loses nothing.
// Keeps the app's first name, so a lesson left unsaved before the rename is still found.
const UNSAVED = 'packet-pushers-unsaved-lesson'
const unsaved = {
  get(): { lesson: LessonDraft; at: string } | null {
    try {
      return JSON.parse(localStorage.getItem(UNSAVED) ?? 'null')
    } catch {
      return null
    }
  },
  set(lesson: LessonDraft) {
    try {
      localStorage.setItem(UNSAVED, JSON.stringify({ lesson, at: new Date().toISOString() }))
    } catch {
      // storage is full or blocked: leaving the lesson still saves it
    }
  },
  clear() {
    try {
      localStorage.removeItem(UNSAVED)
    } catch {
      // nothing was stored either
    }
  },
}

const messageOf = (e: unknown) => (e instanceof Error ? e.message : String(e))
const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b)

/** A name Python can import: "Port status!" is port_status.py */
const fileName = (title: string) => {
  const name = title.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '')
  return `${/^[a-z]/.test(name) ? name : `lesson_${name}`.replace(/_$/, '')}.py`
}

export default function Author({ lessons, runner, save, remove, saveFile, onBack }: Props) {
  const [editing, setEditing] = useState<LessonDraft | null>(null)
  const [error, setError] = useState<string | null>(null)

  // Edits from last time, if the app was closed before it could save them.
  const recovered = useRef(false)
  useEffect(() => {
    if (recovered.current) return
    recovered.current = true
    const left = unsaved.get()
    if (!left) return
    save(left.lesson, left.at).then(unsaved.clear, (e) => setError(`Your last edits aren't saved yet. (${messageOf(e)})`))
  }, [save])

  if (editing)
    return (
      <LessonEditor
        initial={editing}
        runner={runner}
        save={save}
        saveFile={saveFile}
        onDelete={async () => {
          await remove(editing.id)
          unsaved.clear()
          setEditing(null)
        }}
        onClose={() => setEditing(null)}
      />
    )

  return (
    <main className="shell author">
      <header className="author__top">
        <button type="button" className="secondary" onClick={onBack}>← Back to the map</button>
      </header>
      <h1>My lessons</h1>
      <p className="author__help">
        Write your own lessons and play them here. They don't earn XP. To put one in the course for everyone, get its Python file and add it
        to the project on GitHub.
      </p>
      {error && <p role="alert" className="notice">{error}</p>}
      {lessons.length > 0 && (
        <ul className="lessons labs" aria-label="My lessons">
          {lessons.map((l) => (
            <li key={l.id}>
              <span>{l.title.trim() || 'Untitled lesson'}</span>
              <button type="button" className="secondary labs__play" aria-label={`Edit ${l.title.trim() || 'untitled lesson'}`} onClick={() => setEditing(l)}>
                Edit
              </button>
            </li>
          ))}
        </ul>
      )}
      <button type="button" className="primary" onClick={() => setEditing(newLesson())}>New lesson</button>
    </main>
  )
}

type EditorProps = Pick<Props, 'runner' | 'save' | 'saveFile'> & { initial: LessonDraft; onDelete: () => Promise<void>; onClose: () => void }

function LessonEditor({ initial, runner, save, saveFile, onDelete, onClose }: EditorProps) {
  const [lesson, setLesson] = useState(initial)
  const latest = useRef(initial) // what's on screen, for a save that can't wait for a render
  const stored = useRef(initial)
  const [stepId, setStepId] = useState<string | null>(null)
  const [playing, setPlaying] = useState<Lesson | null>(null)
  const [problems, setProblems] = useState<Problem[]>([])
  const [busy, setBusy] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const change = (next: LessonDraft) => {
    latest.current = next
    setLesson(next)
    unsaved.set(next)
  }

  const store = useCallback(async () => {
    const [now, before] = [latest.current, stored.current]
    if (same(now, before)) return
    stored.current = now
    try {
      await save(now)
      if (latest.current === now) unsaved.clear()
    } catch (e) {
      stored.current = before
      throw e
    }
  }, [save])

  useEffect(() => {
    // Phones close apps in the background without asking.
    const leaving = () => {
      if (document.visibilityState === 'hidden') store().catch(() => {})
    }
    document.addEventListener('visibilitychange', leaving)
    return () => document.removeEventListener('visibilitychange', leaving)
  }, [store])

  // The list is at the top of the page and the button at the bottom, so go to it.
  const toFix = useRef<HTMLElement>(null)
  useEffect(() => toFix.current?.focus(), [problems])

  const attempt = async (work: () => Promise<void>, failed: string) => {
    setBusy(true)
    setError(null)
    try {
      await work()
    } catch (e) {
      setError(`${failed} (${messageOf(e)})`)
    } finally {
      setBusy(false)
    }
  }
  const close = () => attempt(async () => { await store(); onClose() }, "Your lesson couldn't be saved. Try again.")
  const check = (then: (lesson: Lesson, python: string) => void) =>
    attempt(async () => {
      await store()
      const result = await checkLesson(runner, latest.current)
      setProblems(result.problems)
      if (result.lesson) then(result.lesson, result.python)
    }, "Your lesson couldn't be checked.")

  if (playing) return <LessonPlayer lesson={playing} runner={runner} record={() => {}} onDone={() => setPlaying(null)} onExit={() => setPlaying(null)} />

  const index = lesson.steps.findIndex((s) => s.id === stepId)
  if (index >= 0) {
    const step = lesson.steps[index]
    const edit = (key: string, value: FieldValue) => {
      const now = latest.current // several fields can change before a render
      change({ ...now, steps: now.steps.map((s) => (s.id === step.id ? { ...s, [key]: value } : s)) })
    }
    return (
      <StepForm
        key={step.id}
        step={step}
        number={index + 1}
        problems={problems.filter((p) => p.step === step.id).map((p) => p.message)}
        onChange={edit}
        onDelete={() => {
          setProblems(problems.filter((p) => p.step !== step.id))
          change({ ...lesson, steps: lesson.steps.filter((s) => s.id !== step.id) })
          setStepId(null)
        }}
        onBack={() => setStepId(null)}
      />
    )
  }

  const add = (type: StepType) => {
    const step = newStep(lesson.id, type)
    change(addStep(lesson, step))
    setStepId(step.id)
  }

  return (
    <main className="shell author">
      <header className="author__top">
        <button type="button" className="secondary" onClick={close} disabled={busy}>← Back to my lessons</button>
      </header>
      <div className="author__field">
        <label htmlFor="lesson-title" className="author__label">Lesson title</label>
        <input id="lesson-title" value={lesson.title} onChange={(e) => change({ ...latest.current, title: e.target.value })} />
      </div>

      {problems.length > 0 && (
        <section ref={toFix} tabIndex={-1} className="author__problem" aria-labelledby="to-fix">
          <h2 id="to-fix">{problems.length} thing{problems.length === 1 ? '' : 's'} to fix</h2>
          <ul>
            {problems.map((p) => {
              const at = lesson.steps.findIndex((s) => s.id === p.step)
              return (
                <li key={p.step + p.message}>
                  {at < 0 ? p.message : (
                    <button type="button" onClick={() => setStepId(p.step)}>
                      Step {at + 1}: {p.message.split('\n')[0]}
                    </button>
                  )}
                </li>
              )
            })}
          </ul>
        </section>
      )}

      <h2 className="author__label">Steps</h2>
      <ol className="author__steps">
        {lesson.steps.map((s, i) => (
          <li key={s.id}>
            <button type="button" className="author__open" onClick={() => setStepId(s.id)}>
              <strong>Step {i + 1}: {STEP_TYPES[s.type]?.name ?? s.type}</strong> <span>{summary(s)}</span>
            </button>
            <button type="button" className="secondary" aria-label={`Move step ${i + 1} up`} disabled={i === 0} onClick={() => change(moveStep(lesson, s.id, -1))}>↑</button>
            <button type="button" className="secondary" aria-label={`Move step ${i + 1} down`} disabled={i === lesson.steps.length - 1} onClick={() => change(moveStep(lesson, s.id, 1))}>↓</button>
          </li>
        ))}
      </ol>

      <div className="author__add" role="group" aria-label="Add a step">
        <h2 className="author__label">Add a step</h2>
        {(Object.keys(STEP_TYPES) as StepType[]).map((t) => (
          <button key={t} type="button" className="author__open" onClick={() => add(t)}>
            <strong>{STEP_TYPES[t].name}</strong> <span>{STEP_TYPES[t].about}</span>
          </button>
        ))}
      </div>

      <button type="button" className="secondary" disabled={busy} onClick={() => check((_, python) => saveFile(fileName(lesson.title), python))}>
        Get the Python file
      </button>
      {!confirming && (
        <button type="button" className="secondary author__delete" onClick={() => setConfirming(true)} disabled={busy}>Delete this lesson</button>
      )}
      {confirming && (
        <div className="author__confirm" role="group" aria-label="Delete this lesson?">
          <p>Delete this lesson? It goes from all your devices, and you can't get it back in the app.</p>
          <button type="button" className="secondary" onClick={() => setConfirming(false)} disabled={busy}>Keep it</button>
          <button type="button" className="secondary author__delete" disabled={busy} onClick={() => attempt(onDelete, "Your lesson wasn't deleted. Try again.")}>
            Delete for good
          </button>
        </div>
      )}

      <footer className="dock">
        {error && <p role="alert" className="author__problem">{error}</p>}
        <button type="button" className="primary" disabled={busy} onClick={() => check(setPlaying)}>
          {busy ? 'Checking…' : 'Check and play'}
        </button>
      </footer>
    </main>
  )
}

/** The start of what the step says, to tell steps apart. */
function summary(step: StepDraft): string {
  const text = (step.type === 'explain' ? step.text : step.prompt) as string | undefined
  return text?.trim().split('\n')[0] || 'Empty'
}
