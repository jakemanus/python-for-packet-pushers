// What a streak reminder says, or null when there's nothing to remind about. Pure, like the rest of the
// engine. It runs on the server (supabase/functions/streak-reminders), which is why this file and the
// engine files it uses import with their .ts endings: the function's runtime needs them.
import { daily } from './daily.ts'
import type { ProgressEvent } from './engine.ts'

export type Reminder = { title: string; body: string }

export function reminder(events: ProgressEvent[], now: Date, timeZone: string): Reminder | null {
  const { today, streak } = daily(events, now, timeZone)
  if (today.met) return null
  return {
    title: streak > 0 ? `Keep your ${streak}-day streak` : 'Time for some Python',
    body: `${today.goal - today.xp} XP to go to reach today's goal.`,
  }
}
