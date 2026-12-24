// Where the event log lives. Progress is never stored directly: the engine derives it from events.
import { openDB } from 'idb'
import type { ProgressEvent } from '../engine/engine'

export interface ProgressStore {
  /** Add an event. Adding one the store already has (same id) does nothing. */
  append(event: ProgressEvent): Promise<void>
  /** Every event, oldest first. */
  all(): Promise<ProgressEvent[]>
}

const byTime = (a: ProgressEvent, b: ProgressEvent) => a.at.localeCompare(b.at) || a.id.localeCompare(b.id)

export class MemoryStore implements ProgressStore {
  private events = new Map<string, ProgressEvent>()
  async append(event: ProgressEvent) {
    if (!this.events.has(event.id)) this.events.set(event.id, structuredClone(event))
  }
  async all() {
    return [...this.events.values()].sort(byTime)
  }
}

// The app's first name. Never change it: saved progress on every device lives under this name.
const DB_NAME = 'packet-pushers'
const EVENTS = 'events'

/** The on-device store: IndexedDB, so progress survives closing the app and works offline. */
export async function openDeviceStore(): Promise<ProgressStore> {
  const db = await openDB(DB_NAME, 1, {
    upgrade(d) {
      d.createObjectStore(EVENTS, { keyPath: 'id' })
    },
  })
  return {
    async append(event) {
      const tx = db.transaction(EVENTS, 'readwrite')
      if (!(await tx.store.getKey(event.id))) await tx.store.add(event)
      await tx.done
    },
    async all() {
      return ((await db.getAll(EVENTS)) as ProgressEvent[]).sort(byTime)
    },
  }
}
