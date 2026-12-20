// Builds the real Runner backed by the Pyodide Web Worker. Kept apart so tests can inject a fake.
import type { PythonRunner } from '../lesson/LessonPlayer'
import { Runner } from './runner'

export function createBrowserRunner(harness: string): PythonRunner {
  return new Runner(() => new Worker(new URL('./python.worker.ts', import.meta.url), { type: 'module' }), { harness, timeoutMs: 10000 })
}
