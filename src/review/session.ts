// Turns today's review cards into a playable lesson, and the player's events into review events.
import type { Course, Lesson, Step } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import type { Card } from '../engine/review'

export const REVIEW_LESSON_ID = 'review'

export function reviewLesson(course: Course, cards: Card[]): { lesson: Lesson; cardOf: Map<string, string> } {
  const steps = new Map<string, Step>()
  for (const u of course.units) {
    for (const l of u.lessons) for (const s of l.steps) steps.set(s.id, s)
    for (const s of u.quiz ?? []) steps.set(s.id, s)
  }
  const drills = new Map((course.drills ?? []).map((d) => [d.id, d]))
  const rewrites = new Map((course.rewrites ?? []).map((r) => [r.id, r]))
  const stepFor = (card: Card): Step | undefined => {
    if (card.kind === 'drill') return drills.get(card.id)?.levels[card.level - 1]
    if (card.kind === 'rewrite') return rewrites.get(card.rewriteId)
    return steps.get(card.id)
  }
  const cardOf = new Map<string, string>()
  const out: Step[] = []
  for (const card of cards) {
    // a step removed from the course just drops out of review
    const step = stepFor(card)
    if (!step || step.type === 'explain') continue
    cardOf.set(step.id, card.id)
    out.push(step)
  }
  return { lesson: { id: REVIEW_LESSON_ID, title: 'Daily review', minutes: out.length, steps: out }, cardOf }
}

/** Only a card's first answer in a session moves it between boxes; retries within the session don't. */
export function reviewRecorder(cardOf: Map<string, string>, record: (e: ProgressEvent) => Promise<void> | void) {
  const answered = new Set<string>()
  return (e: ProgressEvent) => {
    if (e.type === 'lesson_completed') return record({ id: e.id, at: e.at, type: 'review_session_completed' })
    if (e.type !== 'step_answered') return record(e)
    const cardId = cardOf.get(e.stepId)
    if (!cardId || answered.has(cardId)) return
    answered.add(cardId)
    return record({ id: e.id, at: e.at, type: 'review_answered', cardId, correct: e.correct && e.help !== 'answer' })
  }
}
