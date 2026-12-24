// @vitest-environment node
// Checks drafts with real Pyodide, running the course's own Python rules.
import { loadPyodide } from 'pyodide'
import { beforeAll, expect, it } from 'vitest'
import courseJson from '../../public/course.json'
import { parseCourse } from '../course/course'
import { type PythonCore, createPythonCore } from '../runner/pythonCore'
import type { RunInput } from '../runner/protocol'
import { checkLesson } from './checker'
import type { LessonDraft } from './drafts'

let core: PythonCore
const runner = { run: (i: RunInput) => core.run(i.code, i.checks, i.setup, i.files) }

beforeAll(async () => {
  core = await createPythonCore(() => loadPyodide(), parseCourse(courseJson).harness)
}, 60_000)

const draft: LessonDraft = {
  id: 'my-1', title: 'Port status',
  steps: [
    { id: 'my-1-a', type: 'predict', prompt: 'What does this print?', code: 'print(1 + 1)', wrong: ['11'] },
    { id: 'my-1-b', type: 'code', prompt: 'Set `n` to 2.', starter: 'n = 0', solution: 'n = 2', variables: 'n' },
  ],
}

it('turns a draft into a lesson the player can play, and a Python file', async () => {
  const r = await checkLesson(runner, draft)
  expect(r.problems).toEqual([])
  expect(r.lesson?.steps[0]).toMatchObject({ type: 'predict', options: ['11', '2'], answer: 1 })
  expect(r.python).toContain('LESSON = Lesson(')
}, 60_000)

it('says what to fix, and in which step', async () => {
  const r = await checkLesson(runner, { ...draft, steps: [{ ...draft.steps[0], prompt: '' }, draft.steps[1]] })
  expect(r.lesson).toBeNull()
  expect(r.problems).toEqual([{ step: 'my-1-a', message: 'Write the question.' }])
}, 60_000)

it('knows the simulated libraries', async () => {
  const uses = { ...draft.steps[0], code: 'import netmiko\nprint("ok")', wrong: ['no'] }
  expect((await checkLesson(runner, { ...draft, steps: [uses, draft.steps[1]] })).problems).toEqual([])
}, 60_000)

it('explains code that never finishes', async () => {
  const error = { type: 'Timeout', message: 'too long', line: null, traceback: '' }
  const stuck = { run: async () => ({ ok: false, stdout: '', checks: [], error }) }
  await expect(checkLesson(stuck, draft)).rejects.toThrow(/never finishes/i)
})
