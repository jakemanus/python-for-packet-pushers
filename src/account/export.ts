// "Export my data": everything the app knows about the learner, as one JSON file they can keep.
import { type Daily, followedStreak } from '../engine/daily'
import type { Progress, ProgressEvent } from '../engine/engine'
import type { SavedReminder } from '../reminders/reminders'
import type { AccountDetails } from './account'

type Parts = { at: Date; account: AccountDetails | null; progress: Progress; daily: Daily; events: ProgressEvent[]; reminders?: SavedReminder[] }

export function exportJson({ at, account, progress, daily, events, reminders }: Parts): string {
  return JSON.stringify(
    {
      app: 'Python for Packet Pushers',
      exported_at: at.toISOString(),
      account,
      profile: {
        xp: progress.xp,
        rank: progress.rank.name,
        daily_goal: daily.goal,
        streak: followedStreak(daily).streak,
        streak_counts: followedStreak(daily).per === 'week' ? 'weeks' : 'days',
        lessons_done: [...progress.completedLessons],
        labs_done: [...progress.labsDone],
      },
      reminders, // left out when there's no account
      events,
    },
    null,
    2,
  )
}

/** Hands a file to the device's downloads. */
export function downloadFile(name: string, text: string) {
  const url = URL.createObjectURL(new Blob([text], { type: name.endsWith('.json') ? 'application/json' : 'text/x-python' }))
  const a = document.createElement('a')
  a.href = url
  a.download = name
  a.click()
  // the browser may still be reading it when click() returns
  setTimeout(() => URL.revokeObjectURL(url), 60_000)
}
