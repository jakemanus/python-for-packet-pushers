// Shared contract every ProgressStore must pass: on-device now, Supabase later (#14).
import { describe, expect, it } from 'vitest'
import type { ProgressEvent } from '../engine/engine'
import type { ProgressStore } from './store'

const ev = (id: string, at = '2026-12-20T15:00:00Z'): ProgressEvent => ({ id, type: 'lesson_completed', at, lessonId: 'acc-l01' })

export function progressStoreContract(name: string, makeStore: () => Promise<ProgressStore>) {
  describe(`${name} meets the ProgressStore contract`, () => {
    it('starts empty', async () => {
      const store = await makeStore()
      expect(await store.all()).toEqual([])
    })

    it('returns appended events in the order they happened', async () => {
      const store = await makeStore()
      await store.append(ev('b', '2026-12-20T16:00:00Z'))
      await store.append(ev('a', '2026-12-20T15:00:00Z'))
      expect((await store.all()).map((e) => e.id)).toEqual(['a', 'b'])
    })

    it('ignores an event it already has (safe to sync twice)', async () => {
      const store = await makeStore()
      await store.append(ev('a'))
      await store.append(ev('a'))
      expect(await store.all()).toHaveLength(1)
    })

    it('keeps every field of an event', async () => {
      const store = await makeStore()
      const e: ProgressEvent = { id: 'x', type: 'step_answered', at: '2026-12-20T15:00:00Z', lessonId: 'acc-l01', stepId: 's', kind: 'code', correct: true, firstTry: false }
      await store.append(e)
      expect(await store.all()).toEqual([e])
    })
  })
}
