import { useEffect, useMemo, useState } from 'react'
import './App.css'
import { type Course, type Lesson, fetchCourse } from './course/course'
import { type ProgressEvent, progress } from './engine/engine'
import { daily as dailyStatus } from './engine/daily'
import { SkillMap } from './home/SkillMap'
import { GoalPicker, TodayStatus } from './home/Today'
import { LessonPlayer, type PythonRunner } from './lesson/LessonPlayer'
import { createBrowserRunner } from './runner/browser'
import { type ProgressStore, openDeviceStore } from './store/store'

const newEventId = () => globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random()}`

type Props = {
  load?: () => Promise<Course>
  openStore?: () => Promise<ProgressStore>
  makeRunner?: (harness: string) => PythonRunner
  clock?: () => Date
  timeZone?: string
}

const deviceTimeZone = () => Intl.DateTimeFormat().resolvedOptions().timeZone

export default function App({
  load = fetchCourse, openStore = openDeviceStore, makeRunner = createBrowserRunner, clock = () => new Date(), timeZone = deviceTimeZone(),
}: Props) {
  const [course, setCourse] = useState<Course | null>(null)
  const [store, setStore] = useState<ProgressStore | null>(null)
  const [runner, setRunner] = useState<PythonRunner | null>(null)
  const [playing, setPlaying] = useState<Lesson | null>(null)
  const [pickingGoal, setPickingGoal] = useState(false)
  const [events, setEvents] = useState<ProgressEvent[]>([])
  const [error, setError] = useState<string | null>(null)
  const [selectedId, setSelectedId] = useState<string | null>(null)

  useEffect(() => {
    let live = true
    Promise.all([load(), openStore()])
      .then(async ([c, s]) => {
        const evs = await s.all()
        if (!live) return
        setCourse(c)
        setStore(s)
        // Start Python now, so it's warm by the first code step.
        setRunner((r) => r ?? makeRunner(c.harness))
        setEvents(evs)
      })
      .catch((e: unknown) => live && setError(e instanceof Error ? e.message : String(e)))
    return () => {
      live = false
    }
  }, [load, openStore, makeRunner])

  const record = async (e: ProgressEvent) => {
    await store?.append(e) // saved first: what the screen shows is never ahead of the device
    setEvents((evs) => [...evs, e])
  }

  const state = useMemo(() => (course ? progress(course, events) : null), [course, events])
  const selected =
    course?.units.find((u) => u.id === selectedId) ??
    course?.units.find((u) => u.id === state?.nextLesson?.unitId) ??
    course?.units[0]
  const next = state?.nextLesson && course?.units.flatMap((u) => u.lessons).find((l) => l.id === state.nextLesson?.lessonId)
  const started = (state?.completedLessons.size ?? 0) > 0
  // recomputed on every render, so the day rolls over when the app comes back to the front
  const day = course ? dailyStatus(events, clock(), timeZone) : null
  const goalChosen = events.some((e) => e.type === 'goal_set')
  const pickGoal = async (goal: number) => {
    setPickingGoal(false)
    await record({ id: newEventId(), at: clock().toISOString(), type: 'goal_set', goal })
  }

  if (playing && runner) {
    return (
      <LessonPlayer
        lesson={playing}
        runner={runner}
        record={record}
        onDone={() => setPlaying(null)}
        onExit={() => setPlaying(null)}
      />
    )
  }

  return (
    <main className="shell">
      <header className="masthead">
        <div className="masthead__row">
          <h1>Python for Packet Pushers</h1>
          {state && <span className="xp">{state.xp} XP</span>}
        </div>
        {day && goalChosen && <TodayStatus daily={day} onOpenGoal={() => setPickingGoal(!pickingGoal)} />}
        {day && (!goalChosen || pickingGoal) && <GoalPicker current={goalChosen ? day.goal : undefined} onPick={pickGoal} />}
        <p className="tagline">Bring each link up by finishing the device below it.</p>
      </header>

      <section className="map-area">
        {error && (
          <p role="alert" className="notice">
            Couldn't load the lessons. Check your connection and reopen the app. ({error})
          </p>
        )}
        {!course && !error && <p className="notice">Loading lessons…</p>}
        {course && state && selected && (
          <>
            <SkillMap units={course.units} progress={state} selectedId={selected.id} onSelect={setSelectedId} />
            <h2 className="lessons-heading">{selected.title}</h2>
            {selected.lessons.length === 0 ? (
              <p className="notice">Lessons for {selected.title} are on the way.</p>
            ) : (
              <ol className="lessons">
                {selected.lessons.map((l) => {
                  const done = state.completedLessons.has(l.id)
                  return (
                    <li key={l.id} aria-label={`${l.title}${done ? ', done' : ''}`} className={done ? 'is-done' : undefined}>
                      <span>{l.title}</span>
                      <span className="lessons__meta">{done ? 'done' : `${l.minutes} min`}</span>
                    </li>
                  )
                })}
              </ol>
            )}
          </>
        )}
      </section>

      <footer className="dock">
        {next && (
          <button type="button" className="primary" onClick={() => setPlaying(next)} disabled={!runner}>
            {started ? 'Continue' : 'Start'}: {next.title}
          </button>
        )}
      </footer>
    </main>
  )
}
