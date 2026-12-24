import { describe, expect, it } from 'vitest'
import type { ProgressEvent } from './engine'
import { type ReviewOutline, review } from './review'

const course: ReviewOutline = {
  units: [{ id: 'access', lessons: [{ id: 'a1' }] }, { id: 'distribution', lessons: [{ id: 'd1' }] }],
  drills: [{ id: 'recall-01' }, { id: 'recall-02' }],
  drillsUnlockAfter: 'access',
}
const TZ = 'UTC'
let n = 0
const day = (d: number) => new Date(Date.UTC(2026, 11, d, 12)).toISOString() // d past 31 rolls into January
const on = (d: number) => new Date(day(d))
const answered = (d: number, stepId: string, kind: 'tap' | 'code', correct: boolean): ProgressEvent => ({
  id: `e${n++}`, type: 'step_answered', at: day(d), lessonId: 'a1', stepId, kind, correct, firstTry: true,
})
const reviewed = (d: number, cardId: string, correct: boolean): ProgressEvent => ({ id: `e${n++}`, type: 'review_answered', at: day(d), cardId, correct })
const finished = (d: number, lessonId: string): ProgressEvent => ({ id: `e${n++}`, type: 'lesson_completed', at: day(d), lessonId })
const due = (events: ProgressEvent[], d: number) => review(course, events, on(d), TZ).due.map((c) => c.id)

describe('review cards', () => {
  it('a wrong step and a finished code step become cards due the next day; a right tap step does not', () => {
    const events = [answered(1, 't1', 'tap', false), answered(1, 't2', 'tap', true), answered(1, 'c1', 'code', true)]
    expect(due(events, 1)).toEqual([])
    expect(due(events, 2)).toEqual(['c1', 't1'])
  })

  it('right moves a card up a box: due again after 3, 7, 14 then 30 days, then it is mastered', () => {
    let events = [answered(1, 'c1', 'code', true)]
    const steps: [number, number][] = [[2, 3], [5, 7], [12, 14], [26, 30]] // [answered on, next interval]
    for (const [d, gap] of steps) {
      events = [...events, reviewed(d, 'c1', true)]
      expect(due(events, d + gap - 1)).toEqual([])
      expect(due(events, d + gap)).toEqual(['c1'])
    }
    events = [...events, reviewed(56, 'c1', true)]
    const r = review(course, events, on(56), TZ)
    expect(r.mastered).toContain('c1')
    expect(review(course, events, new Date('2027-06-01T12:00:00Z'), TZ).due).toEqual([])
  })

  it('wrong sends a card back to box 1, due the next day', () => {
    const events = [answered(1, 'c1', 'code', true), reviewed(2, 'c1', true), reviewed(5, 'c1', false)]
    expect(review(course, events, on(5), TZ).boxes.c1).toEqual({ box: 1, due: '2026-12-06' })
  })

  it('the daily session takes at most 10 cards, the longest-waiting first', () => {
    const events = Array.from({ length: 12 }, (_, i) => answered(i < 2 ? 1 : 3, `c${String(i).padStart(2, '0')}`, 'code', true))
    const d = due(events, 10)
    expect(d).toHaveLength(10)
    expect(d.slice(0, 2)).toEqual(['c00', 'c01'])
  })
})

describe('rewrite cards', () => {
  const withRewrites: ReviewOutline = {
    ...course, rewrites: [{ id: 'rw-c1-a', of: 'c1' }, { id: 'rw-c1-b', of: 'c1' }, { id: 'rw-c3', of: 'c3' }],
  }
  const cards = (events: ProgressEvent[], d: number) => review(withRewrites, events, on(d), TZ).due

  it('an old code answer comes back as itself first, then as a rewrite, alternating up the boxes', () => {
    let events = [answered(1, 'c1', 'code', true)]
    expect(cards(events, 2)).toEqual([{ id: 'c1', kind: 'step' }])
    events = [...events, reviewed(2, 'c1', true)]
    expect(cards(events, 5)).toEqual([{ id: 'c1', kind: 'rewrite', rewriteId: 'rw-c1-a' }])
    events = [...events, reviewed(5, 'c1', true)]
    expect(cards(events, 12)).toEqual([{ id: 'c1', kind: 'step' }])
    events = [...events, reviewed(12, 'c1', true)]
    expect(cards(events, 26)).toEqual([{ id: 'c1', kind: 'rewrite', rewriteId: 'rw-c1-b' }])
  })

  it('a step with one rewrite reuses it', () => {
    const events = [answered(1, 'c3', 'code', true), reviewed(2, 'c3', true), reviewed(5, 'c3', true), reviewed(12, 'c3', true)]
    expect(cards(events, 26)).toEqual([{ id: 'c3', kind: 'rewrite', rewriteId: 'rw-c3' }])
  })

  it('a step with no rewrite stays the original step', () => {
    expect(cards([answered(1, 'c2', 'code', true), reviewed(2, 'c2', true)], 5)).toEqual([{ id: 'c2', kind: 'step' }])
  })

  it('a missed rewrite sends the card back to the original step the next day', () => {
    const events = [answered(1, 'c1', 'code', true), reviewed(2, 'c1', true), reviewed(5, 'c1', false)]
    expect(cards(events, 6)).toEqual([{ id: 'c1', kind: 'step' }])
  })
})

describe('recall drills', () => {
  it('testing out of the unit unlocks them too', () => {
    const events: ProgressEvent[] = [{ id: `e${n++}`, type: 'unit_tested_out', at: day(1), unitId: 'access' }]
    expect(due(events, 1)).toEqual(['recall-01'])
  })

  it('join review once their unit is finished, one new drill a day, starting at level 1', () => {
    expect(due([], 1)).toEqual([])
    const events = [finished(1, 'a1')]
    const r = review(course, events, on(1), TZ)
    expect(r.due).toEqual([{ id: 'recall-01', kind: 'drill', level: 1 }])
    // after answering it today, no second new drill until tomorrow
    const more = [...events, reviewed(1, 'recall-01', true)]
    expect(due(more, 1)).toEqual([])
    expect(due(more, 2)).toEqual(['recall-02'])
  })

  it('level up as they move up the boxes', () => {
    const events = [finished(1, 'a1'), reviewed(1, 'recall-01', true), reviewed(4, 'recall-01', true)]
    const card = review(course, events, on(11), TZ).due.find((c) => c.id === 'recall-01')
    expect(card).toEqual({ id: 'recall-01', kind: 'drill', level: 3 })
  })
})

describe('review XP', () => {
  it('a finished review session is worth 15 XP; review answers themselves earn nothing', async () => {
    const { progress } = await import('./engine')
    const events: ProgressEvent[] = [reviewed(2, 'c1', true), { id: 'rs', type: 'review_session_completed', at: day(2) }]
    expect(progress({ units: [] }, events).xp).toBe(15)
  })
})
