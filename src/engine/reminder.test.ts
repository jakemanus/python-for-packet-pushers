import { describe, expect, it } from 'vitest'
import type { ProgressEvent } from './engine'
import { reminder } from './reminder'

const TZ = 'America/Chicago'
let n = 0
/** A code step answered on the second try: 10 XP. Noon in Chicago on 2026-12-<d>. */
const tenXp = (d: number): ProgressEvent => ({
  id: `e${n++}`, type: 'step_answered', at: `2026-12-${String(d).padStart(2, '0')}T18:00:00Z`, lessonId: 'L', stepId: `s${n}`, kind: 'code', correct: true, firstTry: false,
})
const goal20: ProgressEvent = { id: 'goal', type: 'goal_set', at: '2026-11-30T18:00:00Z', goal: 20 }
const goalDay = (d: number) => [tenXp(d), tenXp(d)]
/** 7 PM in Chicago on Dec <d>, which is already the next day in UTC. */
const evening = (d: number) => new Date(`2026-12-${String(d + 1).padStart(2, '0')}T01:00:00Z`)

describe('reminder', () => {
  it('names the streak at stake and the XP still needed today', () => {
    const r = reminder([goal20, ...goalDay(1), ...goalDay(2), tenXp(3)], evening(3), TZ)
    expect(r).toEqual({ title: 'Keep your 2-day streak', body: "10 XP to go to reach today's goal." })
  })

  it("says nothing once today's goal is met", () => {
    expect(reminder([goal20, ...goalDay(1), ...goalDay(2)], evening(2), TZ)).toBeNull()
  })

  it('with no streak to lose, it still points at the goal', () => {
    const r = reminder([goal20, ...goalDay(1)], evening(5), TZ)
    expect(r).toEqual({ title: 'Time for some Python', body: "20 XP to go to reach today's goal." })
  })

  describe('following a weekly streak', () => {
    // 100 XP a week, Monday to Sunday: Dec 5 is in the first week, Dec 9 in the second
    const weekly: ProgressEvent = { id: 'mode', type: 'streak_mode_set', at: '2026-11-30T18:00:00Z', mode: 'weekly' }
    const tens = (d: number, count: number) => Array.from({ length: count }, () => tenXp(d))

    it('names the weeks at stake and the XP still needed this week', () => {
      const r = reminder([goal20, weekly, ...tens(5, 10), ...tens(8, 3)], evening(9), TZ)
      expect(r).toEqual({ title: 'Keep your 1-week streak', body: "70 XP to go to reach this week's goal." })
    })

    it("says nothing once the week's goal is met, even on a day off", () => {
      expect(reminder([goal20, weekly, ...tens(8, 10)], evening(9), TZ)).toBeNull()
    })
  })
})
