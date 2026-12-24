// Main-thread side: owns the Python worker, adds a timeout, and replaces the worker if code hangs.
import type { RunInput, RunRequest, RunResult, WorkerMessage } from './protocol'

export type WorkerLike = {
  onmessage: ((e: MessageEvent) => void) | null
  onerror: ((e: ErrorEvent) => void) | null
  postMessage(req: RunRequest): void
  terminate(): void
}

const TIMEOUT_MESSAGE =
  'Your code ran for too long and was stopped. Check for an infinite loop, such as a while loop whose condition never becomes False.'

export class Runner {
  private worker!: WorkerLike
  private ready!: Promise<void>
  private failed = false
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
    this.failed = false
    this.ready = new Promise((resolve, reject) => {
      const fail = (message: string) => {
        this.failed = true
        reject(new Error(message))
      }
      worker.onerror = (e) => fail(e.message || "Python's files didn't load")
      worker.onmessage = (e: MessageEvent<WorkerMessage>) => {
        const msg = e.data
        if (msg.type === 'ready') {
          worker.onerror = null // past loading, errors come back as results
          resolve()
        } else if (msg.type === 'failed') fail(msg.message)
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
    if (this.failed) {
      this.worker.terminate()
      this.start() // a dropped connection, say: this may be the time it works
    }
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
