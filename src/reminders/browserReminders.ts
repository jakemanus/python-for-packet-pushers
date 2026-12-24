// The real Reminders: a push subscription in this browser, and its address and time kept on the server.
import type { SupabaseClient } from '@supabase/supabase-js'
import type { ReminderState, Reminders } from './reminders'

type Saved = { at: string; timeZone: string }
type Row = { remind_at: string; time_zone: string }
const toSaved = (r: Row): Saved => ({ at: r.remind_at.slice(0, 5), timeZone: r.time_zone }) // '19:00:00' in the database
export interface ReminderServer {
  /** The key this browser subscribes with; null until the server has made it. */
  publicKey(): Promise<string | null>
  find(endpoint: string): Promise<Saved | null>
  all(): Promise<Saved[]>
  save(row: Saved & { endpoint: string; p256dh: string; auth: string }): Promise<void>
  remove(endpoint: string): Promise<void>
}

export function supabaseReminders(client: SupabaseClient): ReminderServer {
  return {
    async publicKey() {
      const { data, error } = await client.rpc('push_public_key')
      if (error) throw new Error(error.message)
      return data as string | null
    },
    async find(endpoint) {
      const { data, error } = await client.from('reminders').select('remind_at, time_zone').eq('endpoint', endpoint).maybeSingle<Row>()
      if (error) throw new Error(error.message)
      return data && toSaved(data)
    },
    async all() {
      const { data, error } = await client.from('reminders').select('remind_at, time_zone').order('created_at').overrideTypes<Row[]>()
      if (error) throw new Error(error.message)
      return data.map(toSaved)
    },
    async save({ endpoint, p256dh, auth, at, timeZone }) {
      const { error } = await client.rpc('save_reminder', { endpoint, p256dh, auth, remind_at: at, time_zone: timeZone })
      if (error) throw new Error(error.message)
    },
    async remove(endpoint) {
      const { error } = await client.from('reminders').delete().eq('endpoint', endpoint)
      if (error) throw new Error(error.message)
    },
  }
}

const WANTED = 'pfpp-reminder' // the time the learner asked for on this device, so a dropped subscription can be put back

const bytes = (base64url: string) =>
  Uint8Array.from(atob(base64url.replaceAll('-', '+').replaceAll('_', '/')), (c) => c.charCodeAt(0))
const sameKey = (a: ArrayBuffer | null | undefined, b: Uint8Array) => {
  const have = new Uint8Array(a ?? [])
  return have.length === b.length && have.every((x, i) => x === b[i])
}

const supported = () => 'serviceWorker' in navigator && 'PushManager' in globalThis && 'Notification' in globalThis
const subscription = async () => (await (await navigator.serviceWorker.getRegistration())?.pushManager.getSubscription()) ?? null

export function createBrowserReminders(
  server: ReminderServer, timeZone = () => Intl.DateTimeFormat().resolvedOptions().timeZone,
): Reminders {
  const subscribe = async (at: string): Promise<ReminderState> => {
    const key = await server.publicKey()
    if (!key) throw new Error('Reminders are still being set up. Try again in 15 minutes.')
    const applicationServerKey = bytes(key)
    const { pushManager } = await navigator.serviceWorker.ready
    let sub = await pushManager.getSubscription()
    if (sub && !sameKey(sub.options.applicationServerKey, applicationServerKey)) {
      await sub.unsubscribe()
      sub = null
    }
    sub ??= await pushManager.subscribe({ userVisibleOnly: true, applicationServerKey })
    const { p256dh, auth } = sub.toJSON().keys as { p256dh: string; auth: string }
    await server.save({ endpoint: sub.endpoint, p256dh, auth, at, timeZone: timeZone() })
    localStorage.setItem(WANTED, at)
    return { status: 'on', at }
  }

  return {
    async state() {
      if (!supported()) return { status: 'unsupported' }
      if (Notification.permission === 'denied') return { status: 'blocked' }
      const sub = await subscription()
      const saved = sub && (await server.find(sub.endpoint))
      if (saved) return saved.timeZone === timeZone() ? { status: 'on', at: saved.at } : subscribe(saved.at)
      const wanted = localStorage.getItem(WANTED)
      return wanted && Notification.permission === 'granted' ? subscribe(wanted) : { status: 'off' }
    },
    async turnOn(at) {
      const permission = await Notification.requestPermission()
      if (permission !== 'granted') return { status: permission === 'denied' ? 'blocked' : 'off' }
      return subscribe(at)
    },
    async turnOff() {
      localStorage.removeItem(WANTED)
      const sub = await subscription()
      if (sub) {
        await sub.unsubscribe()
        // out of reach is fine: the server drops an address the first time it stops working
        await server.remove(sub.endpoint).catch(() => {})
      }
      return { status: 'off' }
    },
    saved: async () => (await server.all()).map((r) => ({ at: r.at, time_zone: r.timeZone })),
  }
}
