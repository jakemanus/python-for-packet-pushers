import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { Lesson, Step } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import type { RunInput, RunResult } from '../runner/protocol'
import { LessonPlayer } from './LessonPlayer'

const predict: Step = {
  id: 'p1', type: 'predict', prompt: 'What does this print?', code: 'device = "spine1"\nprint(f"{device} is up")',
  options: ['spine1 is up', '{device} is up', 'device is up'], answer: 0, setup: '',
}
const tap: Step = {
  id: 't1', type: 'tap_fill', prompt: 'Fill the blanks', code: 'name = "leaf2"\nvlan = 20\nprint({0}"{name} uses VLAN {1}")',
  tokens: ['f', '{vlan}', 'vlan', 'r'], answer: ['f', '{vlan}'], setup: '',
}
const reorder: Step = {
  id: 'r1', type: 'reorder', prompt: 'Put the lines in order', setup: '',
  lines: ['asn = 65001', 'peer = "10.1.1.2"', 'print(f"neighbor {peer} remote-as {asn}")'],
}
const bug: Step = {
  id: 'b1', type: 'spot_bug', prompt: 'Tap the broken line', code: 'port = "Et1"\nvlan = 10\nprint("{port} is in VLAN {vlan}")',
  bug_line: 2, fixed_line: 'print(f"{port} is in VLAN {vlan}")', explanation: 'Without the f, Python prints the braces as plain text.', setup: '',
}
const code: Step = { id: 'c1', type: 'code', prompt: 'Go', starter: 'x = 0', solution: 'x = 1', checks: '', hints: [], alternatives: [] }

function play(steps: Step[], run: (i: RunInput) => Promise<RunResult> = async () => ({ ok: true, stdout: '', error: null, checks: [] })) {
  const lesson: Lesson = { id: 'L', title: 'Lesson', minutes: 5, steps }
  const events: ProgressEvent[] = []
  const runner = { run: vi.fn(run) }
  render(<LessonPlayer lesson={lesson} runner={runner} record={(e) => { events.push(e) }} onDone={() => {}} onExit={() => {}} />)
  return { events, runner }
}
const answers = (events: ProgressEvent[]) =>
  events.flatMap((e) => (e.type === 'step_answered' ? [`${e.stepId}:${e.correct ? 'right' : 'wrong'}${e.firstTry ? '' : ' retry'}`] : []))
const click = (name: string | RegExp) => userEvent.click(screen.getByRole('button', { name }))

describe('tap steps', () => {
  it('predict: pick an option, check, and see it was right', async () => {
    const { events } = play([predict, code])
    expect(screen.getByText(/is up/, { selector: 'pre' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /^check$/i })).toBeDisabled()
    await click('spine1 is up')
    await click(/^check$/i)
    expect(screen.getByRole('status')).toHaveTextContent(/correct/i)
    expect(answers(events)).toEqual(['p1:right'])
    expect(events[0]).toMatchObject({ kind: 'tap' })
  })

  it('a wrong answer shows the right one, costs nothing, and comes back later in the lesson', async () => {
    const { events } = play([predict, code])
    await click('{device} is up')
    await click(/^check$/i)
    const status = screen.getByRole('status')
    expect(status).toHaveTextContent(/not quite/i)
    expect(status).toHaveTextContent('spine1 is up')
    await click(/continue/i)
    // the code step, then the predict step again
    await click(/^check$/i)
    await click(/continue/i)
    expect(screen.getByText('What does this print?')).toBeInTheDocument()
    await click('spine1 is up')
    await click(/^check$/i)
    expect(answers(events)).toEqual(['p1:wrong', 'c1:right', 'p1:right retry'])
    expect(screen.getByRole('button', { name: /finish lesson/i })).toBeInTheDocument()
  })

  it('tap-fill: tokens fill the blanks in order and a filled blank can be emptied', async () => {
    const { events } = play([tap, code])
    const blanks = screen.getByRole('group', { name: /code with blanks/i })
    await click('vlan')
    await click('f')
    expect(within(blanks).getByRole('button', { name: 'Blank 0: vlan' })).toBeInTheDocument()
    expect(within(blanks).getByRole('button', { name: 'Blank 1: f' })).toBeInTheDocument()
    await userEvent.click(within(blanks).getByRole('button', { name: 'Blank 0: vlan' })) // empty it
    expect(within(blanks).getByRole('button', { name: 'Blank 0: empty' })).toBeDisabled()
    await click('{vlan}') // goes into the first empty blank
    expect(within(blanks).getByRole('button', { name: 'Blank 0: {vlan}' })).toBeInTheDocument()
    await userEvent.click(within(blanks).getByRole('button', { name: 'Blank 0: {vlan}' }))
    await userEvent.click(within(blanks).getByRole('button', { name: 'Blank 1: f' }))
    await click('f')
    await click('{vlan}')
    await click(/^check$/i)
    expect(screen.getByRole('status')).toHaveTextContent(/correct/i)
    expect(answers(events)).toEqual(['t1:right'])
  })

  it('reorder: building the authored order is right without running Python', async () => {
    const { events, runner } = play([reorder, code])
    await click('asn = 65001')
    await click('peer = "10.1.1.2"')
    await click('print(f"neighbor {peer} remote-as {asn}")')
    await click(/^check$/i)
    expect(await screen.findByRole('status')).toHaveTextContent(/correct/i)
    expect(runner.run).not.toHaveBeenCalled()
    expect(answers(events)).toEqual(['r1:right'])
  })

  it('reorder: another order is right if Python prints the same thing', async () => {
    const run = async (i: RunInput): Promise<RunResult> =>
      i.code.indexOf('print') < i.code.indexOf('asn =')
        ? { ok: false, stdout: '', error: { type: 'NameError', message: "name 'peer' is not defined", line: 1, traceback: '' }, checks: [] }
        : { ok: true, stdout: 'neighbor 10.1.1.2 remote-as 65001\n', error: null, checks: [] }
    const { events } = play([reorder, code], run)
    await click('peer = "10.1.1.2"')
    await click('asn = 65001')
    await click('print(f"neighbor {peer} remote-as {asn}")')
    await click(/^check$/i)
    expect(await screen.findByRole('status')).toHaveTextContent(/correct/i)
    expect(answers(events)).toEqual(['r1:right'])
  })

  it("reorder: an order Python couldn't check is not marked wrong, and can be checked again", async () => {
    let up = false
    const run = async (): Promise<RunResult> => {
      if (!up) throw new Error('failed to fetch')
      return { ok: true, stdout: 'neighbor 10.1.1.2 remote-as 65001\n', error: null, checks: [] }
    }
    const { events } = play([reorder, code], run)
    await click('peer = "10.1.1.2"')
    await click('asn = 65001')
    await click('print(f"neighbor {peer} remote-as {asn}")')
    await click(/^check$/i)
    expect(await screen.findByRole('alert')).toHaveTextContent(/python didn't start/i)
    expect(screen.queryByRole('status')).not.toBeInTheDocument()
    expect(answers(events)).toEqual([])
    up = true
    await click(/^check$/i)
    expect(await screen.findByRole('status')).toHaveTextContent(/correct/i)
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
    expect(answers(events)).toEqual(['r1:right'])
  })

  it('reorder: an order that breaks the program is wrong', async () => {
    const run = async (i: RunInput): Promise<RunResult> =>
      i.code.startsWith('print')
        ? { ok: false, stdout: '', error: { type: 'NameError', message: "name 'peer' is not defined", line: 1, traceback: '' }, checks: [] }
        : { ok: true, stdout: 'neighbor 10.1.1.2 remote-as 65001\n', error: null, checks: [] }
    const { events } = play([reorder, code], run)
    await click('print(f"neighbor {peer} remote-as {asn}")')
    await click('asn = 65001')
    await click('peer = "10.1.1.2"')
    await click(/^check$/i)
    expect(await screen.findByRole('status')).toHaveTextContent(/not quite/i)
    expect(answers(events)).toEqual(['r1:wrong'])
  })

  it('spot the bug: tap the broken line and see the fix explained', async () => {
    const { events } = play([bug, code])
    await click(/line 3: print\("\{port\}/i)
    await click(/^check$/i)
    const status = screen.getByRole('status')
    expect(status).toHaveTextContent(/correct/i)
    expect(status).toHaveTextContent('Without the f, Python prints the braces as plain text.')
    expect(status).toHaveTextContent('print(f"{port} is in VLAN {vlan}")')
    expect(answers(events)).toEqual(['b1:right'])
  })
})
