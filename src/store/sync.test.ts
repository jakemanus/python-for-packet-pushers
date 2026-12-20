import { describe, expect, it } from 'vitest'
import type { ProgressEvent } from '../engine/engine'
import { MemoryStore } from './store'
import { syncLogs } from './sync'

const ev = (id: string, at = '2026-12-20T15:00:00Z'): ProgressEvent => ({ id, type: 'lesson_completed', at, lessonId: id })
const ids = async (s: MemoryStore) => (await s.all()).map((e) => e.id)

describe('syncLogs', () => {
  it('guest progress goes up to the account and the account comes down: both end with the union', async () => {
    const device = new MemoryStore()
    const account = new MemoryStore()
    await device.append(ev('phone', '2026-12-20T15:00:00Z'))
    await account.append(ev('pc', '2026-12-20T14:00:00Z'))
    await account.append(ev('both', '2026-12-20T16:00:00Z'))
    await device.append(ev('both', '2026-12-20T16:00:00Z'))
    const result = await syncLogs(device, account)
    expect(await ids(device)).toEqual(['pc', 'phone', 'both'])
    expect(await ids(account)).toEqual(['pc', 'phone', 'both'])
    expect(result).toEqual({ uploaded: 1, downloaded: 1 })
  })

  it('syncing again moves nothing', async () => {
    const device = new MemoryStore()
    const account = new MemoryStore()
    await device.append(ev('a'))
    await syncLogs(device, account)
    expect(await syncLogs(device, account)).toEqual({ uploaded: 0, downloaded: 0 })
  })

  it('uses a batch upload when the account store has one', async () => {
    const device = new MemoryStore()
    await device.append(ev('a'))
    await device.append(ev('b'))
    const batches: string[][] = []
    const cloud = new MemoryStore()
    const account = {
      append: (e: ProgressEvent) => cloud.append(e),
      all: () => cloud.all(),
      async appendMany(events: ProgressEvent[]) {
        batches.push(events.map((e) => e.id))
        for (const e of events) await cloud.append(e)
      },
    }
    await syncLogs(device, account)
    expect(batches).toEqual([['a', 'b']])
  })
})
