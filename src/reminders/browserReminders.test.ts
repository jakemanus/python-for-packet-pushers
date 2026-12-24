import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { type ReminderServer, createBrowserReminders } from './browserReminders'

const KEY = 'BP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A8'
type Row = Parameters<ReminderServer['save']>[0]

class FakeServer implements ReminderServer {
  key: string | null = KEY
  rows = new Map<string, Row>()
  offline = false
  publicKey = async () => this.key
  find = async (endpoint: string) => {
    if (this.offline) throw new Error('offline')
    return this.rows.get(endpoint) ?? null
  }
  all = async () => [...this.rows.values()]
  save = async (row: Row) => void this.rows.set(row.endpoint, row)
  remove = async (endpoint: string) => {
    if (this.offline) throw new Error('offline')
    this.rows.delete(endpoint)
  }
}

/** Just enough of a browser's push support: one subscription at a time, a new address for each. */
function fakeBrowser(answer: NotificationPermission = 'granted') {
  let made = 0
  let sub: { endpoint: string; options: { applicationServerKey: ArrayBuffer }; toJSON(): object; unsubscribe(): Promise<boolean> } | null = null
  const pushManager = {
    getSubscription: async () => sub,
    subscribe: async ({ applicationServerKey }: { applicationServerKey: Uint8Array<ArrayBuffer> }) => {
      const endpoint = `https://push.example/${++made}`
      sub = {
        endpoint, options: { applicationServerKey: applicationServerKey.buffer },
        toJSON: () => ({ endpoint, keys: { p256dh: 'p', auth: 'a' } }),
        unsubscribe: async () => ((sub = null), true),
      }
      return sub
    },
  }
  const registration = { pushManager }
  vi.stubGlobal('PushManager', class {})
  vi.stubGlobal('Notification', {
    permission: 'default',
    async requestPermission(this: { permission: NotificationPermission }) {
      this.permission = answer
      return answer
    },
  })
  Object.defineProperty(navigator, 'serviceWorker', {
    configurable: true, value: { ready: Promise.resolve(registration), getRegistration: async () => registration },
  })
  return { subscribed: () => sub?.endpoint ?? null, drop: () => (sub = null) }
}

beforeEach(() => localStorage.clear())
afterEach(() => {
  vi.unstubAllGlobals()
  Reflect.deleteProperty(navigator, 'serviceWorker')
})
const chicago = () => 'America/Chicago'

describe('reminders in the browser', () => {
  it('a browser without push says so', async () => {
    expect(await createBrowserReminders(new FakeServer(), chicago).state()).toEqual({ status: 'unsupported' })
  })

  it('turning on saves this device, its time and its time zone', async () => {
    fakeBrowser()
    const server = new FakeServer()
    const reminders = createBrowserReminders(server, chicago)
    expect(await reminders.state()).toEqual({ status: 'off' })
    expect(await reminders.turnOn('19:00')).toEqual({ status: 'on', at: '19:00' })
    expect([...server.rows.values()]).toEqual([{ endpoint: 'https://push.example/1', p256dh: 'p', auth: 'a', at: '19:00', timeZone: 'America/Chicago' }])
    expect(await createBrowserReminders(server, chicago).state()).toEqual({ status: 'on', at: '19:00' })
  })

  it('without permission nothing is saved', async () => {
    fakeBrowser('denied')
    const server = new FakeServer()
    expect(await createBrowserReminders(server, chicago).turnOn('19:00')).toEqual({ status: 'blocked' })
    fakeBrowser('default') // closed the question
    expect(await createBrowserReminders(server, chicago).turnOn('19:00')).toEqual({ status: 'off' })
    expect(server.rows.size).toBe(0)
  })

  it('turning off stops it on this device even when the server is out of reach', async () => {
    const browser = fakeBrowser()
    const server = new FakeServer()
    const reminders = createBrowserReminders(server, chicago)
    await reminders.turnOn('19:00')
    server.offline = true
    expect(await reminders.turnOff()).toEqual({ status: 'off' })
    expect(browser.subscribed()).toBeNull()
    server.offline = false
    expect(await reminders.state()).toEqual({ status: 'off' }) // and it doesn't come back by itself
  })

  it('comes back at the same time after the browser drops the subscription', async () => {
    const browser = fakeBrowser()
    const server = new FakeServer()
    await createBrowserReminders(server, chicago).turnOn('08:00')
    browser.drop()
    expect(await createBrowserReminders(server, chicago).state()).toEqual({ status: 'on', at: '08:00' })
    expect(server.rows.get(browser.subscribed()!)?.at).toBe('08:00')
  })

  it('follows the learner to a new time zone', async () => {
    fakeBrowser()
    const server = new FakeServer()
    await createBrowserReminders(server, chicago).turnOn('19:00')
    await createBrowserReminders(server, () => 'Europe/Paris').state()
    expect([...server.rows.values()].map((r) => r.timeZone)).toEqual(['Europe/Paris'])
  })

  it("says to try later when the server hasn't made its key yet", async () => {
    fakeBrowser()
    const server = new FakeServer()
    server.key = null
    await expect(createBrowserReminders(server, chicago).turnOn('19:00')).rejects.toThrow(/15 minutes/)
  })
})
