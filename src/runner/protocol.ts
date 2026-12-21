// Messages between the app and the Python worker. RunResult mirrors content/pfpp/harness.py's run().
export type CheckResult = { name: string; passed: boolean; got: string; expected: string }
export type RunError = { type: string; message: string; line: number | null; traceback: string }
export type RunResult = { ok: boolean; stdout: string; error: RunError | null; checks: CheckResult[] }

export type RunInput = { code: string; checks: string; setup?: string; /** a lab's files, by name */ files?: Record<string, string> }
export type RunRequest = RunInput & { id: number; harness: string }

export type WorkerMessage =
  | { type: 'ready' }
  | { type: 'result'; id: number; result: RunResult }
  | { type: 'failed'; message: string } // Python itself could not start
