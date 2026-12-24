import { describe, expect, it, vi } from 'vitest'
import type { RunRequest, RunResult } from './protocol'
import { type WorkerLike, Runner } from './runner'

const okResult: RunResult = { ok: true, stdout: '', error: null, checks: [] }

/** A stand-in for the Web Worker: replies like the real worker, or never replies (an infinite loop). */
function fakeWorker(mode: 'reply' | 'hang'): WorkerLike & { terminated: boolean } {
  const w = {
    terminated: false,
    onmessage: null as ((e: MessageEvent) => void) | null,
    onerror: null as ((e: ErrorEvent) => void) | null,
    postMessage(req: RunRequest) {
      if (mode === 'reply') queueMicrotask(() => w.onmessage?.({ data: { type: 'result', id: req.id, result: okResult } } as MessageEvent))
    },
    terminate() {
      w.terminated = true
    },
  }
  queueMicrotask(() => w.onmessage?.({ data: { type: 'ready' } } as MessageEvent)) // Python finished loading
  return w
}

describe('Runner', () => {
  it('sends code to the worker and returns its result', async () => {
    const runner = new Runner(() => fakeWorker('reply'))
    await expect(runner.run({ code: 'x = 1', checks: '' })).resolves.toEqual(okResult)
  })

  it('stops code that runs too long, says so, and starts a fresh Python', async () => {
    const workers: ReturnType<typeof fakeWorker>[] = []
    const make = vi.fn(() => {
      const w = fakeWorker(workers.length === 0 ? 'hang' : 'reply')
      workers.push(w)
      return w
    })
    const runner = new Runner(make, { timeoutMs: 20 })
    const r = await runner.run({ code: 'while True: pass', checks: '' })
    expect(r.ok).toBe(false)
    expect(r.error?.type).toBe('Timeout')
    expect(r.error?.message).toMatch(/infinite loop/i)
    expect(workers[0].terminated).toBe(true)
    await expect(runner.run({ code: 'x = 1', checks: '' })).resolves.toEqual(okResult)
    expect(make).toHaveBeenCalledTimes(2)
  })

  it.each([
    ['Python fails to load', (w: WorkerLike) => w.onmessage?.({ data: { type: 'failed', message: 'failed to fetch' } } as MessageEvent)],
    ['the worker script fails to load', (w: WorkerLike) => w.onerror?.({ message: 'failed to fetch' } as ErrorEvent)],
  ])('when %s, that run says so and the next one tries again', async (_what, fail) => {
    let n = 0
    const runner = new Runner(() => {
      if (n++) return fakeWorker('reply')
      const w: WorkerLike = { onmessage: null, onerror: null, postMessage() {}, terminate() {} }
      queueMicrotask(() => fail(w))
      return w
    })
    await expect(runner.run({ code: 'x = 1', checks: '' })).rejects.toThrow('failed to fetch')
    await expect(runner.run({ code: 'x = 1', checks: '' })).resolves.toEqual(okResult)
    expect(n).toBe(2)
  })
})
