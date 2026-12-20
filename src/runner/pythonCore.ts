// Runs the content harness (content/pfpp/harness.py) inside Pyodide. Used by the worker and by tests.
import type { PyodideAPI } from 'pyodide'
import type { RunResult } from './protocol'

export type PythonCore = { run(code: string, checks: string, setup?: string): Promise<RunResult> }

export async function createPythonCore(load: () => Promise<PyodideAPI>, harness: string): Promise<PythonCore> {
  const py = await load()
  // Load the harness as its own module namespace so learner code never sees or clobbers it.
  const ns = py.globals.get('dict')()
  py.runPython(harness, { globals: ns })
  const runFn = ns.get('run')
  const toJson = py.runPython('import json; json.dumps')
  return {
    async run(code, checks, setup = '') {
      const result = runFn(code, checks, setup)
      try {
        return JSON.parse(toJson(result)) as RunResult
      } finally {
        result.destroy?.()
      }
    },
  }
}
