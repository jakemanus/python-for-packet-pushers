// Main-thread side: owns the Python worker, adds a timeout, and replaces the worker if code hangs.
import type { RunInput, RunRequest, RunResult, WorkerMessage } from './protocol'

export type WorkerLike = {
  onmessage: ((e: MessageEvent) => void) | null
  postMessage(req: RunRequest): void
  terminate(): void
}

const TIMEOUT_MESSAGE =
  'Your code ran for too long and was stopped. Check for an infinite loop, such as a while loop whose condition never becomes False.'

export class Runner {
  private worker!: WorkerLike
  private ready!: Promise<void>
  private pending = new Map<number, (r: RunResult) => void>()
  private nextId = 1
  private readonly timeoutMs: number
  private readonly harness: string

  private readonly makeWorker: () => WorkerLike

  constructor(makeWorker: () => WorkerLike, opts: { timeoutMs?: number; harness?: string } = {}) {
    this.makeWorker = makeWorker
    this.timeoutMs = opts.timeoutMs ?? 5000
    this.harness = opts.harness ?? ''
    this.start()
  }

  private start() {
    const worker = this.makeWorker()
    this.worker = worker
    this.ready = new Promise((resolve, reject) => {
      worker.onmessage = (e: MessageEvent<WorkerMessage>) => {
        const msg = e.data
        if (msg.type === 'ready') resolve()
        else if (msg.type === 'failed') reject(new Error(msg.message))
        else if (msg.type === 'result') {
          this.pending.get(msg.id)?.(msg.result)
          this.pending.delete(msg.id)
        }
      }
    })
    this.ready.catch(() => {}) // surfaced by run()
  }

  /** Wait until Python has loaded (the first load downloads ~10 MB, cached after). */
  whenReady(): Promise<void> {
    return this.ready
  }

  async run(input: RunInput): Promise<RunResult> {
    await this.ready
    const id = this.nextId++
    return new Promise<RunResult>((resolve) => {
      const timer = setTimeout(() => {
        this.pending.delete(id)
        this.worker.terminate()
        this.start()
        resolve({
          ok: false,
          stdout: '',
          checks: [],
          error: { type: 'Timeout', message: TIMEOUT_MESSAGE, line: null, traceback: `Timeout: ${TIMEOUT_MESSAGE}` },
        })
      }, this.timeoutMs)
      this.pending.set(id, (r) => {
        clearTimeout(timer)
        resolve(r)
      })
      this.worker.postMessage({ ...input, id, harness: this.harness })
    })
  }
}
