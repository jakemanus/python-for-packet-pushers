// The progress engine: pure functions from (course, event log) to everything the app shows.
// No UI, no storage, no clock reads. This is the main test seam (see CLAUDE.md).
import { XP } from './config'

export type CourseOutline = { units: { id: string; lessons: { id: string }[] }[] }

type Base = { id: string; at: string } // id is unique per event (dedup across devices); at is ISO time
export type StepAnswered = Base & {
  type: 'step_answered'; lessonId: string; stepId: string; kind: 'tap' | 'code'; correct: boolean; firstTry: boolean
  /** Help used before this answer: a hint, or the answer shown and retyped. */
  help?: 'hint' | 'answer'
}
export type LessonCompleted = Base & { type: 'lesson_completed'; lessonId: string }
export type GoalSet = Base & { type: 'goal_set'; goal: number }
export type ProgressEvent = StepAnswered | LessonCompleted | GoalSet

export type UnitStatus = 'locked' | 'current' | 'done'

export type Progress = {
  xp: number
  completedLessons: Set<string>
  units: Record<string, UnitStatus>
  nextLesson: { unitId: string; lessonId: string } | null
  /** Steps whose answer had to be shown: they go into spaced review (#10). */
  needsReview: Set<string>
}

function stepXp(e: StepAnswered): number {
  if (!e.correct) return 0
  const base = e.kind === 'code' ? XP.codeStep : XP.tapStep
  if (e.help === 'answer') return Math.floor(base * XP.shownAnswerShare)
  return e.firstTry && !e.help ? Math.ceil(base * XP.firstTryMultiplier) : base
}

/** Every event once (deduplicated by id), with the XP it earned. */
export function ledger(events: ProgressEvent[]): { event: ProgressEvent; xp: number }[] {
  const seen = new Set<string>()
  const finished = new Set<string>()
  const out: { event: ProgressEvent; xp: number }[] = []
  for (const e of events) {
    if (seen.has(e.id)) continue
    seen.add(e.id)
    let xp = 0
    if (e.type === 'step_answered') xp = stepXp(e)
    else if (e.type === 'lesson_completed' && !finished.has(e.lessonId)) {
      finished.add(e.lessonId)
      xp = XP.lessonBonus
    }
    out.push({ event: e, xp })
  }
  return out
}

export function progress(course: CourseOutline, events: ProgressEvent[]): Progress {
  const finished = new Set<string>()
  const needsReview = new Set<string>()
  let xp = 0

  for (const { event: e, xp: earned } of ledger(events)) {
    xp += earned
    if (e.type === 'step_answered' && e.help === 'answer') needsReview.add(e.stepId)
    if (e.type === 'lesson_completed') finished.add(e.lessonId)
  }

  const known = new Set(course.units.flatMap((u) => u.lessons.map((l) => l.id)))
  const completedLessons = new Set([...finished].filter((id) => known.has(id)))

  const units: Record<string, UnitStatus> = {}
  let nextLesson: Progress['nextLesson'] = null
  let previousDone = true
  for (const unit of course.units) {
    const done = unit.lessons.length > 0 && unit.lessons.every((l) => completedLessons.has(l.id))
    const status: UnitStatus = done ? 'done' : previousDone && unit.lessons.length > 0 ? 'current' : 'locked'
    units[unit.id] = status
    if (!nextLesson && status === 'current') {
      const next = unit.lessons.find((l) => !completedLessons.has(l.id))
      if (next) nextLesson = { unitId: unit.id, lessonId: next.id }
    }
    previousDone = done
  }

  return { xp, completedLessons, units, nextLesson, needsReview }
}
