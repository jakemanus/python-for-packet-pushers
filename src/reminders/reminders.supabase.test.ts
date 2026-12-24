// Streak reminders against a local Supabase stack: who may see and change them, and when one is due.
import { type SupabaseClient, createClient } from '@supabase/supabase-js'
import { beforeAll, describe, expect, it, vi } from 'vitest'

const need = (name: string): string => {
  const v = import.meta.env[name]
  if (!v) throw new Error(`${name} is not set: start Supabase and export \`npx supabase status -o env\``)
  return v
}
const URL = need('API_URL')
const PUBLISHABLE = need('PUBLISHABLE_KEY')
const options = { auth: { persistSession: false, autoRefreshToken: false } }
const admin = createClient(URL, need('SECRET_KEY'), options)
const anon = createClient(URL, PUBLISHABLE, options)
let n = 0

async function newUser() {
  const email = `reminded${Date.now()}-${n++}@example.com`
  const password = 'test-password-123'
  const { data, error } = await admin.auth.admin.createUser({ email, password, email_confirm: true })
  if (error) throw error
  const client = createClient(URL, PUBLISHABLE, options)
  const signIn = await client.auth.signInWithPassword({ email, password })
  if (signIn.error) throw signIn.error
  return { id: data.user.id, client }
}

const newEndpoint = () => `https://fcm.googleapis.com/fcm/send/test-${Date.now()}-${n++}`
/** A zone where it's around midday now, so "an hour ago" is never yesterday. */
const offset = 12 - new Date().getUTCHours()
const ZONE = `Etc/GMT${offset > 0 ? '-' : '+'}${Math.abs(offset)}` // Etc zones count backwards
const minutesAgo = (m: number) => new Date(Date.now() + offset * 3_600_000 - m * 60_000).toISOString().slice(11, 16)

const save = (client: SupabaseClient, over: Record<string, string> = {}) =>
  client.rpc('save_reminder', { endpoint: newEndpoint(), p256dh: 'key', auth: 'auth', remind_at: '19:00', time_zone: ZONE, ...over })
const mine = async (client: SupabaseClient) => {
  const { data, error } = await client.from('reminders').select('endpoint, remind_at, time_zone')
  if (error) throw error
  return data
}
/** As if the learner had set the reminder on an earlier day. */
const setYesterday = (userId: string) => admin.from('reminders').update({ last_reminded_on: null }).eq('user_id', userId)
const dueFor = async (endpoint: string) => {
  const { data, error } = await admin.rpc('due_reminders')
  if (error) throw error
  return (data as { id: string; endpoint: string; events: unknown[] }[]).find((r) => r.endpoint === endpoint)
}

describe('saving a reminder', () => {
  it('keeps one per device: saving again changes the time', async () => {
    const { client } = await newUser()
    const endpoint = newEndpoint()
    expect((await save(client, { endpoint })).error).toBeNull()
    expect((await save(client, { endpoint, remind_at: '08:00' })).error).toBeNull()
    expect(await mine(client)).toEqual([{ endpoint, remind_at: '08:00:00', time_zone: ZONE }])
  })

  it("is private: nobody else can see it or turn it off, and signed-out visitors can't save one", async () => {
    const [alice, bob] = [await newUser(), await newUser()]
    await save(alice.client)
    expect(await mine(bob.client)).toEqual([])
    await bob.client.from('reminders').delete().eq('user_id', alice.id)
    expect(await mine(alice.client)).toHaveLength(1)
    expect((await save(anon)).error?.code).toBe('42501')
  })

  it('moves with the device when someone else signs in on it', async () => {
    const [alice, bob] = [await newUser(), await newUser()]
    const endpoint = newEndpoint()
    await save(alice.client, { endpoint })
    await save(bob.client, { endpoint })
    expect(await mine(alice.client)).toEqual([])
    expect(await mine(bob.client)).toHaveLength(1)
  })

  it('refuses a time zone that does not exist and an address that is not a push service', async () => {
    const { client } = await newUser()
    expect((await save(client, { time_zone: 'Mars/Olympus' })).error).not.toBeNull()
    expect((await save(client, { endpoint: 'https://example.com/hook' })).error).not.toBeNull()
    expect((await save(client, { endpoint: 'https://example.com/fcm.googleapis.com/' })).error).not.toBeNull()
    expect(await mine(client)).toEqual([])
  })

  it('goes away when the learner turns it off or deletes their account', async () => {
    const [alice, bob] = [await newUser(), await newUser()]
    const endpoint = newEndpoint()
    await save(alice.client, { endpoint })
    await alice.client.from('reminders').delete().eq('endpoint', endpoint)
    expect(await mine(alice.client)).toEqual([])

    await save(bob.client)
    await bob.client.rpc('delete_account')
    expect((await admin.from('reminders').select('id').eq('user_id', bob.id)).data).toEqual([])
  })
})

describe('when a reminder is due', () => {
  let user: Awaited<ReturnType<typeof newUser>>
  beforeAll(async () => {
    user = await newUser()
    const event = { id: 'e1', type: 'lesson_completed', at: '2026-12-20T15:00:00Z', lessonId: 'acc-l01' }
    await user.client.from('events').insert({ id: event.id, at: event.at, body: event })
  })

  it("from its time, in the learner's time zone, once a day, with their progress", async () => {
    const endpoint = newEndpoint()
    await save(user.client, { endpoint, remind_at: minutesAgo(5) })
    await setYesterday(user.id)
    const due = await dueFor(endpoint)
    expect(due?.events).toEqual([expect.objectContaining({ id: 'e1' })])
    await admin.rpc('mark_reminded', { reminder_id: due!.id })
    expect(await dueFor(endpoint)).toBeUndefined()
  })

  it('not before its time, and not hours late', async () => {
    const [early, late] = [newEndpoint(), newEndpoint()]
    await save(user.client, { endpoint: early, remind_at: minutesAgo(-10) })
    await save(user.client, { endpoint: late, remind_at: minutesAgo(90) })
    await setYesterday(user.id)
    expect(await dueFor(early)).toBeUndefined()
    expect(await dueFor(late)).toBeUndefined()
  })

  it("setting a time that has already passed today waits for tomorrow", async () => {
    const endpoint = newEndpoint()
    await save(user.client, { endpoint, remind_at: minutesAgo(5) })
    expect(await dueFor(endpoint)).toBeUndefined()
  })

  it('learners and visitors cannot reach the sending side', async () => {
    for (const client of [user.client, anon]) {
      for (const fn of ['due_reminders', 'send_due_reminders', 'reminder_keys']) {
        expect((await client.rpc(fn)).error?.code, fn).toBe('42501')
      }
    }
  })
})

describe('the streak-reminders function', () => {
  it('turns away a caller without the database secret', async () => {
    const res = await fetch(`${URL}/functions/v1/streak-reminders`, { method: 'POST', headers: { 'x-reminder-secret': 'guess' } })
    expect(res.status).toBe(401)
  })

  it('runs when the database schedule calls it, and makes the key browsers subscribe with', async () => {
    const { client } = await newUser()
    expect((await admin.rpc('send_due_reminders')).error).toBeNull()
    await vi.waitFor(async () => expect((await client.rpc('push_public_key')).data).toMatch(/^B[\w-]{86}$/), { timeout: 15_000, interval: 500 })
  })
})
