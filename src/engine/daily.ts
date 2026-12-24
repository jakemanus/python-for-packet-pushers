// Daily goal, streak, freezes and repair (spec S6), and the optional weekly streak (#27). Pure: the caller passes the clock and time zone.
import { STREAK } from './config.ts'
import { type ProgressEvent, type StreakMode, ledger } from './engine.ts'

export type Daily = {
  goal: number
  today: { xp: number; goal: number; met: boolean }
  streak: number
  freezes: number
  goalDays: string[] // YYYY-MM-DD, local
  frozenDays: string[]
  repairedOn: string[]
  xpByDay: Record<string, number>
  /** Which streak the learner chose to follow. Both are always worked out, so switching loses neither. */
  mode: StreakMode
  /** This Monday-to-Sunday week against the weekly goal, and the weeks in a row that reached it. */
  week: { xp: number; goal: number; met: boolean; streak: number }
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
  let mode: StreakMode = 'daily'
  const goalChanges: { day: string; goal: number }[] = []
  for (const { event, xp } of ledger(events)) {
    const day = localDay(new Date(event.at), timeZone)
    if (event.type === 'goal_set') goalChanges.push({ day, goal: event.goal })
    if (event.type === 'streak_mode_set') mode = event.mode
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

  // A week is judged by the goal it ended on. The week itself absorbs missed days, so there are no freezes here.
  const week = { xp: 0, goal: 0, met: false, streak: 0 }
  const thisWeek = weekOf(today)
  for (let start = active[0] ? weekOf(active[0]) : thisWeek; start <= thisWeek; start = addDays(start, 7)) {
    const end = addDays(start, 6)
    week.xp = 0
    for (let day = start; day <= end && day <= today; day = nextDay(day)) week.xp += xpByDay.get(day) ?? 0
    week.goal = goalOn(end < today ? end : today) * STREAK.weeklyGoalDays
    week.met = week.xp >= week.goal
    if (week.met) week.streak++
    else if (start < thisWeek) week.streak = 0
  }

  const goal = goalOn(today)
  const xp = xpByDay.get(today) ?? 0
  return {
    goal, today: { xp, goal, met: xp >= goal }, streak, freezes, goalDays, frozenDays, repairedOn,
    xpByDay: Object.fromEntries(xpByDay), mode, week,
  }
}

/** The streak the learner follows, with the period it is counted in and how that period is going. */
export function followedStreak(d: Daily): { per: 'day' | 'week'; xp: number; goal: number; met: boolean; streak: number } {
  return d.mode === 'weekly' ? { per: 'week', ...d.week } : { per: 'day', ...d.today, streak: d.streak }
}
