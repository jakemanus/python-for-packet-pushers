import { Suspense, lazy, useCallback, useEffect, useMemo, useState } from 'react'
import './App.css'
import { type Course, type Lab, type Lesson, type Unit, fetchCourse } from './course/course'
import { type ProgressEvent, type StreakMode, progress } from './engine/engine'
import { QUIZ } from './engine/config'
import { daily as dailyStatus, followedStreak } from './engine/daily'
import { SkillMap } from './home/SkillMap'
import { GoalPicker, TodayStatus } from './home/Today'
import { Celebration, type Moment } from './celebrate/Celebration'
import { Profile } from './profile/Profile'
import { review } from './engine/review'
import { incident } from './engine/incident'
import { IncidentCard } from './home/IncidentCard'
import { REVIEW_LESSON_ID, reviewLesson, reviewRecorder } from './review/session'
import { localDay } from './engine/daily'
import type { QuizResult } from './engine/quiz'
import { quizLesson, quizRecorder } from './quiz/session'
import { LessonPlayer, type PythonRunner } from './lesson/LessonPlayer'
import { LabPlayer } from './lab/LabPlayer'
import { createBrowserRunner } from './runner/browser'
import { type ProgressStore, openDeviceStore } from './store/store'
import { syncLogs } from './store/sync'
import type { Account, AccountState } from './account/account'
import { downloadFile, exportJson } from './account/export'
import { PrivacyLink } from './account/PrivacyLink'
import { type LessonDraft, myLessons } from './author/drafts'
import { InstallCard } from './pwa/InstallCard'
import type { Pwa } from './pwa/pwa'
import type { ReminderState, Reminders } from './reminders/reminders'

const Author = lazy(() => import('./author/Author')) // loaded when opened: most visits never write a lesson

const newEventId = () => globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random()}`

type Props = {
  load?: () => Promise<Course>
  openStore?: () => Promise<ProgressStore>
  makeRunner?: (harness: string) => PythonRunner
  clock?: () => Date
  timeZone?: string
  /** Sign-in and cloud sync; without one the app is guest-only. */
  account?: Account | null
  /** Hands an exported file to the learner. */
  saveFile?: (name: string, text: string) => void
  /** Installing and updating the app; without one neither is offered. */
  pwa?: Pwa | null
}

const deviceTimeZone = () => Intl.DateTimeFormat().resolvedOptions().timeZone

export default function App({
  load = fetchCourse, openStore = openDeviceStore, makeRunner = createBrowserRunner, clock = () => new Date(), timeZone = deviceTimeZone(),
  account = null, pwa = null, saveFile = downloadFile,
}: Props) {
  const [accountState, setAccountState] = useState<AccountState>(() => account?.state() ?? { status: 'guest' })
  useEffect(() => account?.subscribe(setAccountState), [account])
  const [pwaState, setPwaState] = useState(() => pwa?.state() ?? null)
  useEffect(() => pwa?.subscribe(setPwaState), [pwa])
  const [course, setCourse] = useState<Course | null>(null)
  const [store, setStore] = useState<ProgressStore | null>(null)
  const [runner, setRunner] = useState<PythonRunner | null>(null)
  const [playing, setPlaying] = useState<Lesson | null>(null)
  const [playingLab, setPlayingLab] = useState<Lab | null>(null)
  const [ticketDay, setTicketDay] = useState<string | null>(null) // set while playingLab is the daily ticket
  const [playRecord, setPlayRecord] = useState<{ fn: (e: ProgressEvent) => Promise<void> | void } | null>(null)
  const [pickingGoal, setPickingGoal] = useState(false)
  const [view, setView] = useState<'home' | 'profile' | 'author'>('home')
  // set when a lesson starts, so its end can be compared with how things stood before
  const [before, setBefore] = useState<
    { lesson: Lesson | null; lab?: Lab; ticket?: boolean; xp: number; rank: string; goalMet: boolean; quiz?: { unit: Unit; result: () => QuizResult } } | null
  >(null)
  const [finished, setFinished] = useState<typeof before>(null)
  const [momentIndex, setMomentIndex] = useState(0)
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
    // then to the account in the background; if that fails (offline), the next sync carries it
    account?.store()?.append(e).catch(() => {})
  }

  const googleAvailable = useCallback(() => account?.googleAvailable() ?? Promise.resolve(false), [account])

  // Sync is a union of the two logs: it merges a guest's progress on sign-in and catches up after offline use.
  // False when the account couldn't be reached.
  const sync = useCallback(async (): Promise<boolean> => {
    const cloud = account?.store()
    if (!store || !cloud) return true
    try {
      const { downloaded } = await syncLogs(store, cloud)
      if (downloaded) setEvents(await store.all())
      return true
    } catch {
      // offline or the backend is unreachable: the device keeps everything, and we try again later
      return false
    }
  }, [account, store])
  useEffect(() => {
    // syncing with an external system: state only changes after the network answers
    // oxlint-disable-next-line react/set-state-in-effect
    if (accountState.status === 'signed_in') void sync()
  }, [accountState, sync])
  const [reminder, setReminder] = useState<ReminderState | null>(null)
  // Checked every time the app opens, not only on the profile: that's what keeps a reminder working after
  // the browser drops its subscription or the learner changes time zone.
  const checkReminder = useCallback(async () => {
    const state = await account?.reminders()?.state().catch(() => null) // offline: next time
    setReminder(state ?? null)
  }, [account])
  useEffect(() => {
    // oxlint-disable-next-line react/set-state-in-effect
    void checkReminder()
  }, [accountState, checkReminder])
  useEffect(() => {
    const again = () => {
      void sync()
      void checkReminder()
    }
    window.addEventListener('online', again)
    return () => window.removeEventListener('online', again)
  }, [sync, checkReminder])

  const state = useMemo(() => (course ? progress(course, events) : null), [course, events])
  const selected =
    course?.units.find((u) => u.id === selectedId) ??
    course?.units.find((u) => u.id === (state?.nextLesson?.unitId ?? state?.nextLab?.unitId)) ??
    course?.units[0]
  const next = state?.nextLesson && course?.units.flatMap((u) => u.lessons).find((l) => l.id === state.nextLesson?.lessonId)
  const nextLab = state?.nextLab && course?.units.flatMap((u) => u.labs ?? []).find((l) => l.id === state.nextLab?.labId)
  const started = (state?.completedLessons.size ?? 0) > 0
  // recomputed on every render, so the day rolls over when the app comes back to the front
  const day = course ? dailyStatus(events, clock(), timeZone) : null
  const goalChosen = events.some((e) => e.type === 'goal_set')
  const pickGoal = async (goal: number) => {
    setPickingGoal(false)
    await record({ id: newEventId(), at: clock().toISOString(), type: 'goal_set', goal })
  }

  const pickMode = async (mode: StreakMode) => {
    setPickingGoal(false)
    await record({ id: newEventId(), at: clock().toISOString(), type: 'streak_mode_set', mode })
  }

  const exportData = async () => {
    if (!course || !store) throw new Error('still loading')
    let complete = await sync() // so progress from the learner's other devices is in the file
    const reminders = await account?.reminders()?.saved().catch(() => {
      complete = false
      return undefined
    })
    const all = await store.all()
    const at = clock()
    const json = exportJson({
      at, account: account?.details() ?? null, progress: progress(course, all), daily: dailyStatus(all, at, timeZone), events: all, reminders,
    })
    saveFile(`python-for-packet-pushers-${localDay(at, timeZone)}.json`, json)
    return { complete }
  }

  const setReminderTo = async (change: (r: Reminders) => Promise<ReminderState>) => {
    const reminders = account?.reminders()
    if (!reminders) throw new Error('signed out')
    const state = await change(reminders)
    setReminder(state)
    return state
  }

  const reviewToday = course
    ? review(
        { units: course.units, drills: course.drills ?? [], drillsUnlockAfter: course.drills_unlock_after ?? '', rewrites: course.rewrites },
        events, clock(), timeZone,
      )
    : null
  const session = course && reviewToday ? reviewLesson(course, reviewToday.due) : null
  const cardsDue = session?.lesson.steps.length ?? 0

  const startLesson = (
    lesson: Lesson, rec: (e: ProgressEvent) => Promise<void> | void = record, quiz?: { unit: Unit; result: () => QuizResult },
  ) => {
    if (state && day) setBefore({ lesson, xp: state.xp, rank: state.rank.name, goalMet: followedStreak(day).met, quiz })
    setPlayRecord({ fn: rec })
    setPlaying(lesson)
  }
  const ticket = course
    ? incident(
        { units: course.units, incidents: course.incidents ?? [], incidentsUnlockAfter: course.incidents_unlock_after ?? '' },
        events, clock(), timeZone,
      )
    : null
  const ticketLab = course?.incidents?.find((i) => i.id === ticket?.id)
  const ticketNeeds = course?.units.find((u) => u.id === course.incidents_unlock_after)

  const startLab = (lab: Lab, forDay: string | null = null) => {
    if (state && day) setBefore({ lesson: null, lab, ticket: forDay !== null, xp: state.xp, rank: state.rank.name, goalMet: followedStreak(day).met })
    setTicketDay(forDay)
    setPlayingLab(lab)
  }
  const startQuiz = (unit: Unit) => {
    const quiz = quizRecorder(unit, record)
    startLesson(quizLesson(unit), quiz.record, { unit, result: quiz.result })
  }

  if (playingLab && runner) {
    return (
      <LabPlayer
        lab={playingLab}
        ticketDay={ticketDay ?? undefined}
        runner={runner}
        record={record}
        clock={clock}
        onDone={() => {
          setFinished(before)
          setMomentIndex(0)
          setPlayingLab(null)
        }}
        onExit={() => setPlayingLab(null)}
      />
    )
  }

  if (playing && runner) {
    return (
      <LessonPlayer
        lesson={playing}
        quiz={Boolean(before?.quiz)}
        clock={clock}
        runner={runner}
        record={playRecord?.fn ?? record}
        onDone={() => {
          setFinished(before)
          setMomentIndex(0)
          setPlaying(null)
        }}
        onExit={() => setPlaying(null)}
      />
    )
  }

  const moments: Moment[] = []
  if (finished && state && day) {
    const xp = state.xp - finished.xp
    if (finished.lab) moments.push({ kind: finished.ticket ? 'incident' : 'lab', title: finished.lab.title, xp })
    else if (finished.quiz) moments.push({ kind: 'quiz', unit: finished.quiz.unit.title, ...finished.quiz.result(), xp })
    else if (finished.lesson?.id === REVIEW_LESSON_ID) moments.push({ kind: 'review', xp })
    else if (finished.lesson) moments.push({ kind: 'lesson', title: finished.lesson.title, xp })
    const followed = followedStreak(day)
    if (!finished.goalMet && followed.met) moments.push({ kind: 'goal', ...followed })
    if (state.rank.name !== finished.rank) moments.push({ kind: 'rank', name: state.rank.name, next: state.rank.next?.name ?? null })
  }
  const moment = moments[momentIndex]
  if (moment) {
    return (
      <Celebration
        moment={moment}
        onContinue={() => (momentIndex + 1 < moments.length ? setMomentIndex(momentIndex + 1) : setFinished(null))}
      />
    )
  }

  // how this browser can put the app on the home screen, if it can
  const install = pwaState?.canInstall
    ? { onInstall: () => void pwa?.install() }
    : pwaState?.iphone === 'browser'
      ? { iphone: { account: account && accountState.status } }
      : undefined

  if (view === 'author' && runner) {
    const saveLesson = (lesson: LessonDraft, at = clock().toISOString()) =>
      record({ id: newEventId(), at, type: 'lesson_saved', lessonId: lesson.id, lesson })
    const removeLesson = (lessonId: string) => record({ id: newEventId(), at: clock().toISOString(), type: 'lesson_deleted', lessonId })
    return (
      <Suspense fallback={<main className="shell"><p className="notice">Loading…</p></main>}>
        <Author lessons={myLessons(events)} runner={runner} save={saveLesson} remove={removeLesson} saveFile={saveFile} onBack={() => setView('home')} />
      </Suspense>
    )
  }

  if (view === 'profile' && course && state && day) {
    return (
      <Profile
        xp={state.xp}
        rank={state.rank}
        lessonsDone={state.completedLessons.size}
        labsDone={state.labsDone.size}
        units={course.units}
        daily={day}
        today={localDay(clock(), timeZone)}
        onPickGoal={pickGoal}
        onPickMode={pickMode}
        onBack={() => setView('home')}
        install={install}
        account={
          account && {
            state: accountState,
            onSendLink: (email) => account.sendSignInLink(email),
            onCode: pwaState?.iphone === 'installed' ? (email, code) => account.signInWithCode(email, code) : undefined,
            onSignOut: () => void account.signOut(),
            googleAvailable,
            onGoogle: () => account.signInWithGoogle(),
          }
        }
        reminder={
          reminder && accountState.status === 'signed_in'
            ? { state: reminder, onTurnOn: (at) => setReminderTo((r) => r.turnOn(at)), onTurnOff: () => setReminderTo((r) => r.turnOff()) }
            : null
        }
        yourData={{ onExport: exportData, onDelete: account && accountState.status === 'signed_in' ? () => account.deleteAccount() : null }}
      />
    )
  }

  return (
    <main className="shell">
      <header className="masthead">
        <div className="masthead__row">
          <h1>Python for Packet Pushers</h1>
          {state && (
            <button type="button" className="xp" onClick={() => setView('profile')} aria-label={`Profile: ${state.rank.name}, ${state.xp} XP`}>
              {state.xp} XP
            </button>
          )}
        </div>
        {day && goalChosen && <TodayStatus daily={day} onOpenGoal={() => setPickingGoal(!pickingGoal)} />}
        {day && (!goalChosen || pickingGoal) && (
          <GoalPicker
            current={goalChosen ? day.goal : undefined} onPick={pickGoal}
            mode={day.mode} onPickMode={goalChosen ? pickMode : undefined}
          />
        )}
        <p className="tagline">Bring each link up by finishing the device below it.</p>
      </header>

      <section className="map-area">
        {pwaState?.updateReady && (
          <button type="button" className="secondary secondary--wide" onClick={() => pwa?.update()}>
            Update ready: restart the app
          </button>
        )}
        {started && install && !pwaState?.installDismissed && (
          <InstallCard {...install} onDismiss={() => pwa?.dismissInstall()} />
        )}
        {error && (
          <p role="alert" className="notice">
            Couldn't load the lessons. Check your connection and reopen the app. ({error})
          </p>
        )}
        {!course && !error && <p className="notice">Loading lessons…</p>}
        {course && state && selected && (
          <>
            {ticket && ticketLab && (
              <IncidentCard
                title={ticketLab.title}
                status={ticket.status}
                needs={ticketNeeds?.title ?? ''}
                disabled={!runner}
                onOpen={() => startLab(ticketLab, ticket.day)}
              />
            )}
            <SkillMap units={course.units} progress={state} selectedId={selected.id} onSelect={setSelectedId} />
            <h2 className="lessons-heading">{selected.title}</h2>
            {selected.lessons.length === 0 && (selected.labs ?? []).length === 0 && (
              <p className="notice">Lessons for {selected.title} are on the way.</p>
            )}
            {selected.lessons.length > 0 && (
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
            {(selected.labs ?? []).length > 0 && (
              <LabList unit={selected} units={course.units} state={state} onStart={(lab) => startLab(lab)} disabled={!runner} />
            )}
            {selected.quiz && selected.quiz.length > 0 && state.units[selected.id] === 'current' && (
              <div className="testout">
                <p>Know this already? Get {Math.ceil(selected.quiz.length * QUIZ.passShare)} of {selected.quiz.length} right to skip these lessons.</p>
                <button type="button" className="secondary" onClick={() => startQuiz(selected)} disabled={!runner}>
                  Test out of {selected.title}
                </button>
              </div>
            )}
          </>
        )}
        <button type="button" className="secondary secondary--wide" onClick={() => setView('author')} disabled={!runner}>
          My lessons: write your own
        </button>
        <PrivacyLink />
      </section>

      <footer className="dock dock--stack">
        {session && cardsDue > 0 && (
          <button
            type="button"
            className="secondary secondary--wide"
            onClick={() => startLesson(session.lesson, reviewRecorder(session.cardOf, record))}
            disabled={!runner}
          >
            Review: {cardsDue} card{cardsDue === 1 ? '' : 's'}
          </button>
        )}
        {next && (
          <button type="button" className="primary" onClick={() => startLesson(next)} disabled={!runner}>
            {started ? 'Continue' : 'Start'}: {next.title}
          </button>
        )}
        {!next && nextLab && (
          <button type="button" className="primary" onClick={() => startLab(nextLab)} disabled={!runner}>
            Boss lab: {nextLab.title}
          </button>
        )}
      </footer>
    </main>
  )
}

type LabListProps = {
  unit: Unit; units: Unit[]; state: NonNullable<ReturnType<typeof progress>>; onStart: (lab: Lab) => void; disabled: boolean
}

/** A unit's boss labs. Locked until the unit below is done; each can be replayed once cleared. */
function LabList({ unit, units, state, onStart, disabled }: LabListProps) {
  const open = state.units[unit.id] !== 'locked'
  const below = units[units.findIndex((u) => u.id === unit.id) - 1]
  return (
    <>
      {!open && below && <p className="notice">Finish {below.title} to unlock the boss labs.</p>}
      <ol className="lessons labs">
        {(unit.labs ?? []).map((l) => {
          const cleared = state.labsDone.has(l.id)
          return (
            <li key={l.id} aria-label={`${l.title}${cleared ? ', cleared' : ''}`} className={cleared ? 'is-done' : undefined}>
              <span>{l.title}</span>
              {open ? (
                <button type="button" className="secondary labs__play" onClick={() => onStart(l)} disabled={disabled} aria-label={`${cleared ? 'Replay' : 'Play'} lab: ${l.title}`}>
                  {cleared ? 'Replay' : 'Play'}
                </button>
              ) : (
                <span className="lessons__meta">locked</span>
              )}
            </li>
          )
        })}
      </ol>
    </>
  )
}
