// The progress engine: pure functions from (course, event log) to everything the app shows.
// No UI, no storage, no clock reads. This is the main test seam (see CLAUDE.md).
import { RANKS, XP } from './config.ts'

export type CourseOutline = { units: { id: string; lessons: { id: string }[]; labs?: { id: string }[] }[] }

type Base = { id: string; at: string } // id is unique per event (dedup across devices); at is ISO time
export type StepAnswered = Base & {
  type: 'step_answered'; lessonId: string; stepId: string; kind: 'tap' | 'code'; correct: boolean; firstTry: boolean
  /** Help used before this answer: a hint, or the answer shown and retyped. */
  help?: 'hint' | 'answer'
}
export type LessonCompleted = Base & { type: 'lesson_completed'; lessonId: string }
export type GoalSet = Base & { type: 'goal_set'; goal: number }
/** Whether the streak counts days or weeks. The last choice wins; daily until one is made. */
export type StreakMode = 'daily' | 'weekly'
export type StreakModeSet = Base & { type: 'streak_mode_set'; mode: StreakMode }
export type LabCompleted = Base & { type: 'lab_completed'; labId: string; /** cleared after the answer was shown */ help?: 'answer' }
/** Solved a day's incident ticket. `day` is the local day the ticket was for: it pays once per day, on any device. */
export type IncidentCompleted = Base & { type: 'incident_completed'; incidentId: string; day: string; /** solved after the answer was shown */ help?: 'answer' }
export type ReviewAnswered = Base & { type: 'review_answered'; cardId: string; correct: boolean }
export type ReviewSessionCompleted = Base & { type: 'review_session_completed' }
/** Passed a unit's test-out quiz: its lessons count as done, without lesson bonuses. */
export type UnitTestedOut = Base & { type: 'unit_tested_out'; unitId: string }
/** Saved a lesson the learner wrote. The whole draft each time; the last save wins. The engine never looks inside (see src/author/drafts.ts). */
export type LessonSaved = Base & { type: 'lesson_saved'; lessonId: string; lesson: unknown }
export type LessonDeleted = Base & { type: 'lesson_deleted'; lessonId: string }
export type ProgressEvent =
  | StepAnswered | LessonCompleted | GoalSet | LabCompleted | ReviewAnswered | ReviewSessionCompleted | UnitTestedOut | IncidentCompleted
  | StreakModeSet | LessonSaved | LessonDeleted

export type UnitStatus = 'locked' | 'current' | 'done'

export type Progress = {
  xp: number
  completedLessons: Set<string>
  units: Record<string, UnitStatus>
  nextLesson: { unitId: string; lessonId: string } | null
  /** The first lab not yet cleared in an open unit, once no lesson is waiting. */
  nextLab: { unitId: string; labId: string } | null
  /** Steps whose answer had to be shown: they go into spaced review (#10). */
  needsReview: Set<string>
  labsDone: Set<string>
  rank: Rank
}

/** `next` is what the next rank asks for; its unit is '' once that unit is finished. */
export type Rank = { name: string; next: { name: string; xp: number; unit: string; labs: number } | null }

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
  const labs = new Set<string>()
  const incidentDays = new Set<string>()
  const out: { event: ProgressEvent; xp: number }[] = []
  for (const e of events) {
    if (seen.has(e.id)) continue
    seen.add(e.id)
    let xp = 0
    if (e.type === 'step_answered') xp = stepXp(e)
    else if (e.type === 'lesson_completed' && !finished.has(e.lessonId)) {
      finished.add(e.lessonId)
      xp = XP.lessonBonus
    } else if (e.type === 'review_session_completed') {
      xp = XP.reviewSession
    } else if (e.type === 'lab_completed' && !labs.has(e.labId)) {
      labs.add(e.labId)
      xp = e.help === 'answer' ? Math.floor(XP.lab * XP.shownAnswerShare) : XP.lab
    } else if (e.type === 'incident_completed' && !incidentDays.has(e.day)) {
      incidentDays.add(e.day)
      xp = e.help === 'answer' ? Math.floor(XP.incident * XP.shownAnswerShare) : XP.incident
    }
    out.push({ event: e, xp })
  }
  return out
}

export function progress(course: CourseOutline, events: ProgressEvent[]): Progress {
  const finished = new Set<string>()
  const needsReview = new Set<string>()
  const labsDone = new Set<string>()
  const testedOut = new Set<string>()
  let xp = 0

  for (const { event: e, xp: earned } of ledger(events)) {
    xp += earned
    if (e.type === 'step_answered' && e.help === 'answer') needsReview.add(e.stepId)
    if (e.type === 'lesson_completed') finished.add(e.lessonId)
    if (e.type === 'lab_completed') labsDone.add(e.labId)
    if (e.type === 'unit_tested_out') testedOut.add(e.unitId)
  }
  for (const unit of course.units) if (testedOut.has(unit.id)) for (const l of unit.lessons) finished.add(l.id)

  const known = new Set(course.units.flatMap((u) => u.lessons.map((l) => l.id)))
  const completedLessons = new Set([...finished].filter((id) => known.has(id)))

  const units: Record<string, UnitStatus> = {}
  let nextLesson: Progress['nextLesson'] = null
  let nextLab: Progress['nextLab'] = null
  let previousDone = true
  for (const unit of course.units) {
    const labs = unit.labs ?? []
    const empty = unit.lessons.length === 0 && labs.length === 0
    const done = !empty && unit.lessons.every((l) => completedLessons.has(l.id)) && labs.every((l) => labsDone.has(l.id))
    const status: UnitStatus = done ? 'done' : previousDone && !empty ? 'current' : 'locked'
    units[unit.id] = status
    if (status === 'current') {
      const lesson = unit.lessons.find((l) => !completedLessons.has(l.id))
      if (!nextLesson && lesson) nextLesson = { unitId: unit.id, lessonId: lesson.id }
      const lab = labs.find((l) => !labsDone.has(l.id))
      if (!nextLab && !lesson && lab) nextLab = { unitId: unit.id, labId: lab.id }
    }
    previousDone = done
  }
  if (nextLesson) nextLab = null

  return { xp, completedLessons, units, nextLesson, nextLab, needsReview, labsDone, rank: rankFor(ranksIn(course.units), xp, units, labsDone.size) }
}

/** The ranks a course offers: up to the first one whose unit it doesn't have yet. */
export function ranksIn(units: { id: string }[]) {
  const missing = RANKS.findIndex((r) => r.unit && !units.some((u) => u.id === r.unit))
  return missing < 0 ? RANKS : RANKS.slice(0, missing)
}

function rankFor(ranks: ReturnType<typeof ranksIn>, xp: number, units: Record<string, UnitStatus>, labs: number): Rank {
  let i = 0
  while (i + 1 < ranks.length) {
    const r = ranks[i + 1]
    if (xp < r.xp || (r.unit && units[r.unit] !== 'done') || labs < r.labs) break
    i++
  }
  const next = ranks[i + 1]
  if (!next) return { name: ranks[i].name, next: null }
  const unit = next.unit && units[next.unit] !== 'done' ? next.unit : ''
  return { name: ranks[i].name, next: { name: next.name, xp: next.xp, unit, labs: next.labs } }
}
