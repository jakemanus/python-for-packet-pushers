import { describe, expect, it } from 'vitest'
import type { ProgressEvent } from '../../../src/engine/engine.ts'
import { type DueReminder, type ReminderDb, sendDue } from './sendDue.ts'
import { type PushKeys, newKeys } from './webpush.ts'

const now = new Date('2026-12-25T01:00:00Z') // 7 PM on the 24th in Chicago
const done: ProgressEvent[] = ['a', 'b', 'c'].map((id) => ({
  id, type: 'step_answered', at: '2026-12-24T18:00:00Z', lessonId: 'L', stepId: id, kind: 'code', correct: true, firstTry: true,
})) // 45 XP: past the usual goal of 40

async function device(id: string, events: ProgressEvent[] = []): Promise<DueReminder> {
  return { id, endpoint: `https://push.example/${id}`, p256dh: (await newKeys()).publicKey, auth: 'BTBZMqHH6r4Tts7J_aSIgg', time_zone: 'America/Chicago', events }
}

class FakeDb implements ReminderDb {
  reminded: string[] = []
  removed: string[] = []
  stored: PushKeys | null
  private rows: DueReminder[]
  constructor(rows: DueReminder[], stored: PushKeys | null) {
    this.rows = rows
    this.stored = stored
  }
  keys = async () => this.stored
  saveKeys = async (k: PushKeys) => (this.stored ??= k)
  due = async () => this.rows
  markReminded = async (id: string) => void this.reminded.push(id)
  remove = async (id: string) => void this.removed.push(id)
}

/** A push service that answers per device, and remembers who it was asked to reach. */
function pushService(answers: Record<string, number | Error> = {}) {
  const reached: string[] = []
  const send = async (req: Request) => {
    const id = new URL(req.url).pathname.slice(1)
    reached.push(id)
    const answer = answers[id] ?? 201
    if (answer instanceof Error) throw answer
    return new Response(null, { status: answer })
  }
  return { reached, send }
}

describe('sending the reminders that are due', () => {
  it("reminds a learner who hasn't met today's goal, and leaves alone one who has", async () => {
    const db = new FakeDb([await device('behind'), await device('done', done)], await newKeys())
    const { reached, send } = pushService()
    expect(await sendDue(db, send, now)).toEqual({ sent: 1, goalMet: 1, removed: 0, failed: 0 })
    expect(reached).toEqual(['behind'])
    expect(db.reminded).toEqual(['behind'])
  })

  it('forgets a device whose subscription has ended', async () => {
    const db = new FakeDb([await device('gone')], await newKeys())
    await sendDue(db, pushService({ gone: 410 }).send, now)
    expect(db.removed).toEqual(['gone'])
    expect(db.reminded).toEqual([])
  })

  it('a push service that is down is tried again next time, and the others still get theirs', async () => {
    const db = new FakeDb([await device('error'), await device('offline'), await device('ok')], await newKeys())
    const { send } = pushService({ error: 503, offline: new Error('no route') })
    expect(await sendDue(db, send, now)).toEqual({ sent: 1, goalMet: 0, removed: 0, failed: 2 })
    expect(db.reminded).toEqual(['ok'])
    expect(db.removed).toEqual([])
  })

  it('makes the signing keys on its first run and keeps them', async () => {
    const db = new FakeDb([], null)
    await sendDue(db, pushService().send, now)
    const first = db.stored
    expect(first?.publicKey).toMatch(/^B[\w-]{86}$/)
    await sendDue(db, pushService().send, now)
    expect(db.stored).toEqual(first)
  })
})
