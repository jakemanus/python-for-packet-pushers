/// <reference lib="webworker" />
// Runs learner code in real Python (Pyodide), off the main thread so the UI never freezes.
import { loadPyodide, version } from 'pyodide'
import type { RunRequest, WorkerMessage } from './protocol'
import { type PythonCore, createPythonCore } from './pythonCore'

declare const self: DedicatedWorkerGlobalScope
const post = (m: WorkerMessage) => self.postMessage(m)

const indexURL = new URL(`${import.meta.env.BASE_URL}pyodide-${version}/`, self.location.origin).toString()
const pyodide = loadPyodide({ indexURL })
let core: Promise<PythonCore> | null = null

pyodide.then(
  () => post({ type: 'ready' }),
  (e: unknown) => post({ type: 'failed', message: e instanceof Error ? e.message : String(e) }),
)

self.onmessage = async (e: MessageEvent<RunRequest>) => {
  const { id, code, checks, setup, files, harness } = e.data
  core ??= createPythonCore(() => pyodide, harness)
  const result = await (await core).run(code, checks, setup, files)
  post({ type: 'result', id, result })
}
