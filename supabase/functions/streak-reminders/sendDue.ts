// One round of reminders: for each device whose time has come, ask the engine if there's anything to say, and push it.
import type { ProgressEvent } from '../../../src/engine/engine.ts'
import { reminder } from '../../../src/engine/reminder.ts'
import { type PushKeys, type PushTarget, newKeys, pushRequest } from './webpush.ts'

export type DueReminder = PushTarget & { id: string; time_zone: string; events: ProgressEvent[] }

export interface ReminderDb {
  /** null until the first run has made them. */
  keys(): Promise<PushKeys | null>
  /** Stores the keys unless there are some already; returns the ones to use. */
  saveKeys(keys: PushKeys): Promise<PushKeys>
  /** Devices whose reminder time has just passed and that haven't been reminded today. */
  due(): Promise<DueReminder[]>
  markReminded(id: string): Promise<void>
  remove(id: string): Promise<void>
}

export async function sendDue(db: ReminderDb, send: (req: Request) => Promise<Response>, now: Date) {
  const keys = (await db.keys()) ?? (await db.saveKeys(await newKeys()))
  const count = { sent: 0, goalMet: 0, removed: 0, failed: 0 }

  const remind = async (to: DueReminder): Promise<keyof typeof count> => {
    const message = reminder(to.events, now, to.time_zone)
    if (!message) return 'goalMet'
    const res = await send(await pushRequest(to, JSON.stringify(message), keys, now))
    if (res.status === 404 || res.status === 410) {
      // the learner blocked notifications or cleared the site: this address will never work again
      await db.remove(to.id)
      return 'removed'
    }
    if (!res.ok) throw new Error(`the push service answered ${res.status}: ${await res.text()}`)
    await db.markReminded(to.id)
    return 'sent'
  }

  for (const to of await db.due()) {
    try {
      count[await remind(to)]++
    } catch (e) {
      // not marked, so the next round tries again while the time is still right
      console.error(`reminder ${to.id} failed:`, e instanceof Error ? e.message : e)
      count.failed++
    }
  }
  return count
}
