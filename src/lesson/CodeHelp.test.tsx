import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { CodeStep, Lesson } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import type { RunResult } from '../runner/protocol'
import { LessonPlayer } from './LessonPlayer'

const step: CodeStep = {
  id: 'c1', type: 'code', prompt: 'Make msg.', starter: 'msg = None\n', solution: 'msg = f"{device} up"\n',
  checks: '', hints: ['Use an f-string', 'Put device in braces', 'msg = f"{device} up"'], alternatives: [],
}
const pass: RunResult = { ok: true, stdout: '', error: null, checks: [] }
const fail: RunResult = { ok: false, stdout: '', error: null, checks: [{ name: 'msg is right', passed: false, got: 'None', expected: "'leaf1 up'" }] }
const crash: RunResult = {
  ok: false, stdout: 'before\n', checks: [],
  error: {
    type: 'NameError', message: "name 'devce' is not defined", line: 1,
    traceback: 'Traceback (most recent call last):\n  File "<your code>", line 1, in <module>\nNameError: name \'devce\' is not defined',
  },
}

function setup(results: RunResult[]) {
  const lesson: Lesson = { id: 'L', title: 'L', minutes: 1, steps: [step] }
  const events: ProgressEvent[] = []
  render(
    <LessonPlayer lesson={lesson} runner={{ run: vi.fn(async () => results.shift()!) }} record={(e) => { events.push(e) }} onDone={() => {}} onExit={() => {}} />,
  )
  const answered = () => events.filter((e) => e.type === 'step_answered')
  return { answered }
}
const click = (name: RegExp) => userEvent.click(screen.getByRole('button', { name }))

describe('code step help', () => {
  it('reveals hints one at a time, at most three, and a hinted answer loses only the first-try bonus', async () => {
    const { answered } = setup([pass])
    await click(/hint \(3 left\)/i)
    expect(screen.getByText('Use an f-string')).toBeInTheDocument()
    expect(screen.queryByText('Put device in braces')).not.toBeInTheDocument()
    await click(/hint \(2 left\)/i)
    await click(/hint \(1 left\)/i)
    expect(screen.getByText('msg = f"{device} up"')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /hint/i })).not.toBeInTheDocument()
    await click(/^check$/i)
    expect(answered()).toEqual([expect.objectContaining({ correct: true, firstTry: true, help: 'hint' })])
  })

  it('offers the answer only after one real attempt; retyping it earns half XP and queues it for review', async () => {
    const { answered } = setup([fail, pass])
    expect(screen.queryByRole('button', { name: /show answer/i })).not.toBeInTheDocument()
    await click(/^check$/i)
    await click(/show answer/i)
    expect(screen.getByText('msg = f"{device} up"', { selector: 'pre' })).toBeInTheDocument()
    expect(screen.getByText(/type it in yourself/i)).toBeInTheDocument()
    const editor = screen.getByRole('textbox', { name: /your code/i })
    expect(editor).toHaveValue('msg = None\n') // nothing pasted for you
    await click(/^check$/i)
    expect(answered()[1]).toMatchObject({ correct: true, help: 'answer' })
  })

  it('a failed check shows its name, got vs expected; an error shows printed output and the full traceback', async () => {
    setup([fail, crash])
    await click(/^check$/i)
    expect(screen.getByText('msg is right')).toBeInTheDocument()
    expect(screen.getByText(/got None, expected 'leaf1 up'/)).toBeInTheDocument()
    await click(/^check$/i)
    expect(screen.getByText(/NameError on line 1/)).toBeInTheDocument()
    expect(screen.getByText(/name 'devce' is not defined/, { selector: 'p' })).toBeInTheDocument()
    expect(screen.getByText(/Traceback \(most recent call last\)/)).toBeInTheDocument()
    expect(screen.getByText('before')).toBeInTheDocument()
  })
})
