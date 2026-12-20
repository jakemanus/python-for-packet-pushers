import { describe, expect, it, vi } from 'vitest'
import type { RunRequest, RunResult } from './protocol'
import { type WorkerLike, Runner } from './runner'

const okResult: RunResult = { ok: true, stdout: '', error: null, checks: [] }

/** A stand-in for the Web Worker: replies like the real worker, or never replies (an infinite loop). */
function fakeWorker(mode: 'reply' | 'hang'): WorkerLike & { terminated: boolean } {
  const w = {
    terminated: false,
    onmessage: null as ((e: MessageEvent) => void) | null,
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
})
