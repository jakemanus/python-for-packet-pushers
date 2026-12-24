// Daily goal, streak, freezes and repair (spec S6). Pure: the caller passes the clock and time zone.
import { STREAK } from './config.ts'
import { type ProgressEvent, ledger } from './engine.ts'

export type Daily = {
  goal: number
  today: { xp: number; goal: number; met: boolean }
  streak: number
  freezes: number
  goalDays: string[] // YYYY-MM-DD, local
  frozenDays: string[]
  repairedOn: string[]
  xpByDay: Record<string, number>
}

/** The local calendar day (YYYY-MM-DD) of an instant in a time zone. */
export function localDay(at: Date, timeZone: string): string {
  // en-CA formats as YYYY-MM-DD
  return new Intl.DateTimeFormat('en-CA', { timeZone, year: 'numeric', month: '2-digit', day: '2-digit' }).format(at)
}

export function addDays(day: string, n: number): string {
  const d = new Date(`${day}T00:00:00Z`)
  d.setUTCDate(d.getUTCDate() + n)
  return d.toISOString().slice(0, 10)
}
const nextDay = (day: string) => addDays(day, 1)

/** The Monday on or before a day. */
export function weekOf(day: string): string {
  const dow = (new Date(`${day}T00:00:00Z`).getUTCDay() + 6) % 7 // Monday = 0
  return addDays(day, -dow)
}

/** XP per Monday-to-Sunday week for the last `weeks` weeks up to `today`, oldest first. */
export function weeklyTotals(xpByDay: Record<string, number>, today: string, weeks: number) {
  const thisWeek = weekOf(today)
  return Array.from({ length: weeks }, (_, i) => {
    const start = addDays(thisWeek, -7 * (weeks - 1 - i))
    let xp = 0
    for (let d = 0; d < 7; d++) xp += xpByDay[addDays(start, d)] ?? 0
    return { weekOf: start, xp }
  })
}

export function daily(events: ProgressEvent[], now: Date, timeZone: string): Daily {
  const today = localDay(now, timeZone)
  const xpByDay = new Map<string, number>()
  const goalChanges: { day: string; goal: number }[] = []
  for (const { event, xp } of ledger(events)) {
    const day = localDay(new Date(event.at), timeZone)
    if (event.type === 'goal_set') goalChanges.push({ day, goal: event.goal })
    if (xp) xpByDay.set(day, (xpByDay.get(day) ?? 0) + xp)
  }
  // the goal for a day is the last one set on or before it
  const goalOn = (day: string) => {
    let g: number = STREAK.defaultGoal
    for (const c of goalChanges) if (c.day <= day) g = c.goal
    return g
  }

  let streak = 0
  let freezes = 0
  let weekRun = 0
  let brokenStreak = 0 // the streak lost on the previous day, if it was lost
  const repairMonths = new Set<string>()
  const goalDays: string[] = []
  const frozenDays: string[] = []
  const repairedOn: string[] = []
  const earn = () => (freezes = Math.min(STREAK.maxFreezes, freezes + 1))

  const active = [...xpByDay.keys()].filter((d) => d <= today).sort()
  for (let day = active[0]; day && day <= today; day = nextDay(day)) {
    const goal = goalOn(day)
    const xp = xpByDay.get(day) ?? 0
    const justBroken = brokenStreak
    brokenStreak = 0

    if (xp >= goal) {
      goalDays.push(day)
      const month = day.slice(0, 7)
      if (justBroken && xp >= goal * STREAK.repairMultiple && !repairMonths.has(month)) {
        repairMonths.add(month)
        repairedOn.push(day)
        streak = justBroken
      }
      streak++
      weekRun++
      if (weekRun % STREAK.weekLength === 0) earn()
      if (xp >= goal * STREAK.bigDayMultiple) earn()
    } else if (day < today && streak > 0) {
      // a finished day under the goal
      if (freezes > 0) {
        freezes--
        frozenDays.push(day)
      } else {
        brokenStreak = streak
        streak = 0
        weekRun = 0
      }
    }
  }

  const goal = goalOn(today)
  const xp = xpByDay.get(today) ?? 0
  return { goal, today: { xp, goal, met: xp >= goal }, streak, freezes, goalDays, frozenDays, repairedOn, xpByDay: Object.fromEntries(xpByDay) }
}
