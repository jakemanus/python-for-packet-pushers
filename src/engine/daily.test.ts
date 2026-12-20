import { describe, expect, it } from 'vitest'
import { daily, weeklyTotals } from './daily'
import type { ProgressEvent } from './engine'

// Each right first-try code step is 15 XP. Times are UTC; the learner is in Chicago unless stated.
const TZ = 'America/Chicago'
let n = 0
function xpAt(at: string, xp: number): ProgressEvent[] {
  // build events worth exactly `xp`: 15s then 10s then 5s (tap, not first try)
  const out: ProgressEvent[] = []
  let left = xp
  const push = (kind: 'code' | 'tap', firstTry: boolean, worth: number) => {
    while (left >= worth) {
      out.push({ id: `e${n++}`, type: 'step_answered', at, lessonId: 'L', stepId: `s${n}`, kind, correct: true, firstTry })
      left -= worth
    }
  }
  push('code', true, 15)
  push('code', false, 10)
  push('tap', false, 5)
  if (left) throw new Error('xp must be a multiple of 5')
  return out
}
const goal = (at: string, g: number): ProgressEvent => ({ id: `g${n++}`, type: 'goal_set', at, goal: g })
/** Noon in Chicago on 2026-12-<d> (18:00 UTC). */
const day = (d: number) => `2026-12-${String(d).padStart(2, '0')}T18:00:00Z`
const now = (d: number) => new Date(day(d))
/** XP per day, starting on Dec 1, with a 20 XP goal set first. */
function days(xps: number[], extra: ProgressEvent[] = []): ProgressEvent[] {
  return [goal('2026-11-30T18:00:00Z', 20), ...xps.flatMap((x, i) => (x ? xpAt(day(i + 1), x) : [])), ...extra]
}

describe('daily goal', () => {
  it('defaults to Regular (40) until you pick one, and is changeable anytime', () => {
    expect(daily([], now(1), TZ).goal).toBe(40)
    expect(daily([goal(day(1), 80)], now(1), TZ).goal).toBe(80)
  })

  it("is a floor, not a cap: today's XP keeps counting past it", () => {
    const d = daily(days([0, 0, 120]), now(3), TZ)
    expect(d.today).toEqual({ xp: 120, goal: 20, met: true })
  })

  it('a day is local midnight to midnight in your time zone', () => {
    // 05:30 UTC on Dec 2 is still Dec 1 in Chicago (UTC-6) but Dec 2 in UTC
    const events = [goal('2026-11-30T00:00:00Z', 20), ...xpAt('2026-12-02T05:30:00Z', 20)]
    expect(daily(events, new Date('2026-12-02T05:45:00Z'), TZ).today.xp).toBe(20) // still the 1st in Chicago
    expect(daily(events, new Date('2026-12-02T18:00:00Z'), TZ).today.xp).toBe(0) // the 2nd in Chicago
    expect(daily(events, new Date('2026-12-02T18:00:00Z'), 'UTC').today.xp).toBe(20)
  })
})

describe('streak', () => {
  it('counts days in a row where the goal was hit, including today once hit', () => {
    expect(daily(days([20, 25, 20]), now(3), TZ).streak).toBe(3)
  })

  it("today not done yet doesn't break the streak", () => {
    expect(daily(days([20, 20, 0]), now(3), TZ).streak).toBe(2)
  })

  it('a missed day with no freeze resets it', () => {
    const d = daily(days([20, 20, 0, 20]), now(4), TZ)
    expect(d.streak).toBe(1)
  })

  it('a day under the goal counts as missed', () => {
    expect(daily(days([20, 15, 20]), now(3), TZ).streak).toBe(1)
  })
})

describe('freezes', () => {
  it('earns one per full week of goal days, banks at most 2, and one covers a missed day automatically', () => {
    const week = [20, 20, 20, 20, 20, 20, 20]
    let d = daily(days(week), now(7), TZ)
    expect(d).toMatchObject({ streak: 7, freezes: 1 })
    d = daily(days([...week, 0, 20]), now(9), TZ)
    expect(d).toMatchObject({ streak: 8, freezes: 0 }) // the frozen day keeps the streak but doesn't add to it
    expect(d.frozenDays).toEqual(['2026-12-08'])
    d = daily(days([...week, ...week, ...week]), now(21), TZ)
    expect(d.freezes).toBe(2)
  })

  it('a 3x-goal day earns one too', () => {
    expect(daily(days([60]), now(1), TZ).freezes).toBe(1)
    expect(daily(days([60, 0, 20]), now(3), TZ)).toMatchObject({ streak: 2, freezes: 0 })
  })

  it('two missed days need two freezes', () => {
    expect(daily(days([60, 60, 0, 0, 20]), now(5), TZ)).toMatchObject({ streak: 3, freezes: 0 })
    expect(daily(days([60, 0, 0, 20]), now(4), TZ).streak).toBe(1)
  })
})

describe('streak repair', () => {
  it('2x goal the day after a break restores the streak', () => {
    const d = daily(days([20, 20, 20, 0, 40]), now(5), TZ)
    expect(d.streak).toBe(4)
    expect(d.repairedOn).toEqual(['2026-12-05'])
  })

  it('only the day right after the break', () => {
    expect(daily(days([20, 20, 0, 0, 40]), now(5), TZ).streak).toBe(1)
  })

  it('once a calendar month', () => {
    const xs = [20, 20, 0, 40, 20, 0, 40]
    expect(daily(days(xs), now(7), TZ).streak).toBe(1)
    expect(daily(days(xs), now(7), TZ).repairedOn).toEqual(['2026-12-04'])
  })

  it('a new month allows another repair', () => {
    const events = [
      goal('2026-11-01T18:00:00Z', 20),
      ...xpAt('2026-11-27T18:00:00Z', 20), ...xpAt('2026-11-29T18:00:00Z', 40), // repair in November
      ...xpAt('2026-11-30T18:00:00Z', 20), ...xpAt('2026-12-02T18:00:00Z', 40), // and in December
    ]
    const d = daily(events, now(2), TZ)
    expect(d.repairedOn).toEqual(['2026-11-29', '2026-12-02'])
    expect(d.streak).toBe(4)
  })
})

describe('calendar', () => {
  it('lists the days the goal was hit, for the profile calendar', () => {
    expect(daily(days([20, 0, 20]), now(3), TZ).goalDays).toEqual(['2026-12-01', '2026-12-03'])
  })
})

describe('weekly totals', () => {
  it('sums XP per Monday-to-Sunday week, newest last, including empty weeks', () => {
    // Dec 1 2026 is a Tuesday. Weeks: Nov 30-Dec 6, Dec 7-13, Dec 14-20
    const d = daily(days([20, 0, 0, 0, 0, 20, 30, 0, 0, 0, 0, 0, 0, 0, 45]), now(15), TZ)
    expect(weeklyTotals(d.xpByDay, '2026-12-15', 3)).toEqual([
      { weekOf: '2026-11-30', xp: 40 }, // Dec 1 and Dec 6
      { weekOf: '2026-12-07', xp: 30 },
      { weekOf: '2026-12-14', xp: 45 },
    ])
  })
})
