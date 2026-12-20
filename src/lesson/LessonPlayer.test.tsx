import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { Lesson } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import type { RunInput, RunResult } from '../runner/protocol'
import { LessonPlayer } from './LessonPlayer'

const lesson: Lesson = {
  id: 'acc-l01',
  title: 'Print and variables',
  minutes: 5,
  steps: [
    { id: 'e1', type: 'explain', body: '<p>Variables store values.</p>', example: 'print("leaf1")', example_output: 'leaf1\n' },
    {
      id: 'c1', type: 'code', prompt: 'Make <code>msg</code>.', starter: 'msg = None\n', solution: 'msg = "hi"\n',
      checks: 'check("msg is right", msg, "hi")\n', hints: [], alternatives: [],
    },
  ],
}

const pass: RunResult = { ok: true, stdout: 'hi\n', error: null, checks: [{ name: 'msg is right', passed: true, got: "'hi'", expected: "'hi'" }] }
const fail: RunResult = { ok: false, stdout: '', error: null, checks: [{ name: 'msg is right', passed: false, got: 'None', expected: "'hi'" }] }

function setup(results: RunResult[]) {
  const run = vi.fn<(input: RunInput) => Promise<RunResult>>(async () => results.shift()!)
  const events: ProgressEvent[] = []
  const onDone = vi.fn()
  render(<LessonPlayer lesson={lesson} runner={{ run }} record={(e) => { events.push(e) }} onDone={onDone} onExit={() => {}} />)
  return { run, events, onDone }
}

describe('LessonPlayer', () => {
  it('shows one step at a time, starting with the explanation and its real output', () => {
    setup([])
    expect(screen.getByText('Variables store values.')).toBeInTheDocument()
    expect(screen.getByText('leaf1')).toBeInTheDocument()
    expect(screen.getByRole('progressbar', { name: /step 1 of 2/i })).toBeInTheDocument()
  })

  it('runs your code as Python with the step checks and shows what failed', async () => {
    const { run, events } = setup([fail])
    await userEvent.click(screen.getByRole('button', { name: /continue/i }))
    const editor = screen.getByRole('textbox', { name: /your code/i })
    expect(editor).toHaveValue('msg = None\n')
    await userEvent.click(screen.getByRole('button', { name: /check/i }))
    expect(run).toHaveBeenCalledWith({ code: 'msg = None\n', checks: 'check("msg is right", msg, "hi")\n', setup: '' })
    expect(await screen.findByText(/1 check failed/i)).toBeInTheDocument()
    expect(screen.getByText(/got None, expected 'hi'/)).toBeInTheDocument()
    expect(events).toEqual([expect.objectContaining({ type: 'step_answered', stepId: 'c1', correct: false, firstTry: true, kind: 'code' })])
  })

  it('records a right answer and the finished lesson, then hands back to the map', async () => {
    const { events, onDone } = setup([fail, pass])
    await userEvent.click(screen.getByRole('button', { name: /continue/i }))
    const editor = screen.getByRole('textbox', { name: /your code/i })
    await userEvent.click(screen.getByRole('button', { name: /check/i }))
    await screen.findByText(/1 check failed/i)
    await userEvent.clear(editor)
    await userEvent.type(editor, 'msg = "hi"')
    await userEvent.click(screen.getByRole('button', { name: /check/i }))
    expect(await screen.findByText(/all checks passed/i)).toBeInTheDocument()
    expect(screen.getByText('hi')).toBeInTheDocument() // print output
    await userEvent.click(screen.getByRole('button', { name: /finish lesson/i }))
    expect(events.map((e) => e.type)).toEqual(['step_answered', 'step_answered', 'lesson_completed'])
    expect(events[1]).toMatchObject({ correct: true, firstTry: false })
    expect(new Set(events.map((e) => e.id)).size).toBe(3)
    expect(onDone).toHaveBeenCalled()
  })

  it('leaves the lesson only after the finish is saved', async () => {
    let save!: () => void
    const onDone = vi.fn()
    render(
      <LessonPlayer
        lesson={{ ...lesson, steps: [lesson.steps[0]] }}
        runner={{ run: async () => pass }}
        record={() => new Promise<void>((r) => { save = r })}
        onDone={onDone}
        onExit={() => {}}
      />,
    )
    await userEvent.click(screen.getByRole('button', { name: /continue/i }))
    expect(onDone).not.toHaveBeenCalled()
    save()
    await vi.waitFor(() => expect(onDone).toHaveBeenCalled())
  })
})
