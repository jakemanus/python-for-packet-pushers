// Spaced review (spec S5): Leitner boxes, the daily session, recall drills. Pure.
import { REVIEW } from './config'
import { addDays, localDay } from './daily'
import type { ProgressEvent } from './engine'

export type ReviewOutline = {
  units: { id: string; lessons: { id: string }[] }[]
  drills: { id: string }[]
  drillsUnlockAfter: string
  rewrites?: { id: string; of: string }[] // other ways to write a code step's answer
}
export type Card =
  | { id: string; kind: 'step' }
  | { id: string; kind: 'drill'; level: number }
  | { id: string; kind: 'rewrite'; rewriteId: string } // id is the original step, so its box carries on
export type Review = {
  due: Card[] // today's session, at most REVIEW.sessionSize
  boxes: Record<string, { box: number; due: string }>
  mastered: string[]
}

export function review(course: ReviewOutline, events: ProgressEvent[], now: Date, timeZone: string): Review {
  const today = localDay(now, timeZone)
  const drillIds = new Set(course.drills.map((d) => d.id))
  const boxes: Record<string, { box: number; due: string }> = {}
  const mastered = new Set<string>()
  const finished = new Set<string>()
  const drillsStartedOn = new Map<string, string>()
  const seen = new Set<string>()

  for (const e of events) {
    if (seen.has(e.id)) continue
    seen.add(e.id)
    const day = localDay(new Date(e.at), timeZone)
    if (e.type === 'lesson_completed') finished.add(e.lessonId)
    if (e.type === 'unit_tested_out') for (const l of course.units.find((u) => u.id === e.unitId)?.lessons ?? []) finished.add(l.id)
    if (e.type === 'step_answered') {
      const enters = !e.correct || e.kind === 'code'
      if (enters && !boxes[e.stepId] && !mastered.has(e.stepId)) boxes[e.stepId] = { box: 1, due: addDays(day, 1) }
    }
    if (e.type === 'review_answered') {
      if (drillIds.has(e.cardId) && !drillsStartedOn.has(e.cardId)) drillsStartedOn.set(e.cardId, day)
      const box = boxes[e.cardId]?.box ?? 1
      if (!e.correct) boxes[e.cardId] = { box: 1, due: addDays(day, 1) }
      else if (box >= REVIEW.intervals.length) {
        delete boxes[e.cardId]
        mastered.add(e.cardId)
      } else boxes[e.cardId] = { box: box + 1, due: addDays(day, REVIEW.intervals[box]) }
    }
  }

  const cardFor = (id: string): Card => {
    const box = boxes[id]?.box ?? 1
    if (drillIds.has(id)) return { id, kind: 'drill', level: box }
    const turn = REVIEW.rewriteBoxes.findIndex((b) => b === box)
    const rewrites = turn < 0 ? [] : (course.rewrites ?? []).filter((r) => r.of === id)
    return rewrites.length ? { id, kind: 'rewrite', rewriteId: rewrites[turn % rewrites.length].id } : { id, kind: 'step' }
  }
  const due = Object.entries(boxes)
    .filter(([, b]) => b.due <= today)
    .sort(([a, x], [b, y]) => (x.due === y.due ? a.localeCompare(b) : x.due.localeCompare(y.due)))
    .map(([id]) => cardFor(id))

  // a new recall drill each day once its unit is done, while there's room in the session
  const unit = course.units.find((u) => u.id === course.drillsUnlockAfter)
  const unlocked = !!unit && unit.lessons.length > 0 && unit.lessons.every((l) => finished.has(l.id))
  const startedToday = [...drillsStartedOn.values()].filter((d) => d === today).length
  if (unlocked && startedToday < REVIEW.newDrillsPerDay) {
    const next = course.drills.find((d) => !drillsStartedOn.has(d.id) && !mastered.has(d.id))
    if (next) due.push(cardFor(next.id))
  }

  return { due: due.slice(0, REVIEW.sessionSize), boxes, mastered: [...mastered] }
}
