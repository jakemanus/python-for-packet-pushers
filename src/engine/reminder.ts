// What a streak reminder says, or null when there's nothing to remind about. Pure, like the rest of the
// engine. It runs on the server (supabase/functions/streak-reminders), which is why this file and the
// engine files it uses import with their .ts endings: the function's runtime needs them.
import { daily, followedStreak } from './daily.ts'
import type { ProgressEvent } from './engine.ts'

export type Reminder = { title: string; body: string }

export function reminder(events: ProgressEvent[], now: Date, timeZone: string): Reminder | null {
  const { per, xp, goal, met, streak } = followedStreak(daily(events, now, timeZone))
  if (met) return null
  return {
    title: streak > 0 ? `Keep your ${streak}-${per} streak` : 'Time for some Python',
    body: `${goal - xp} XP to go to reach ${per === 'week' ? "this week's" : "today's"} goal.`,
  }
}
