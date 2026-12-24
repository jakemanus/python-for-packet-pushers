import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import type { AnotherWayStep, CodeStep, Lesson, Step } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import { LessonPlayer } from './LessonPlayer'

const another: AnotherWayStep = {
  id: 'a1', type: 'another_way', prompt: 'Which ones build the same msg?', setup: 'device = "spine2"\nasn = 65001', target: 'msg',
  reference: 'msg = f"{device} uses AS{asn}"',
  variants: [
    { code: 'msg = device + " uses AS" + str(asn)', same: true, why: 'Joining with + works, but numbers need str() first.' },
    { code: 'msg = device + " uses AS" + asn', same: false, why: "TypeError: you can't add a string and a number." },
  ],
  when_to_use: 'Prefer f-strings.',
}
const code: CodeStep = {
  id: 'c1', type: 'code', prompt: 'Go', starter: 'x = 0', solution: 'x = 1', checks: '', hints: [],
  alternatives: ['x = 2 - 1', 'x = int("1")'],
}

function play(steps: Step[]) {
  const lesson: Lesson = { id: 'L', title: 'L', minutes: 1, steps }
  const events: ProgressEvent[] = []
  render(
    <LessonPlayer lesson={lesson} runner={{ run: async () => ({ ok: true, stdout: '', error: null, checks: [] }) }} record={(e) => { events.push(e) }} onDone={() => {}} onExit={() => {}} />,
  )
  return events
}
const variant = (code: string) => screen.getByRole('group', { name: code })

describe('another way', () => {
  it('shows the reference and each variant; you mark each same or different', async () => {
    const events = play([another, code])
    expect(screen.getByText('msg = f"{device} uses AS{asn}"')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /^check$/i })).toBeDisabled()
    await userEvent.click(within(variant('msg = device + " uses AS" + str(asn)')).getByRole('button', { name: /same/i }))
    await userEvent.click(within(variant('msg = device + " uses AS" + asn')).getByRole('button', { name: /different/i }))
    await userEvent.click(screen.getByRole('button', { name: /^check$/i }))
    const status = screen.getByRole('status')
    expect(status).toHaveTextContent(/correct/i)
    expect(status).toHaveTextContent('Prefer f-strings.')
    expect(events[0]).toMatchObject({ stepId: 'a1', kind: 'tap', correct: true })
  })

  it('a wrong call explains each variant and comes back later', async () => {
    const events = play([another, code])
    await userEvent.click(within(variant('msg = device + " uses AS" + str(asn)')).getByRole('button', { name: /same/i }))
    await userEvent.click(within(variant('msg = device + " uses AS" + asn')).getByRole('button', { name: /same/i }))
    await userEvent.click(screen.getByRole('button', { name: /^check$/i }))
    const status = screen.getByRole('status')
    expect(status).toHaveTextContent(/not quite/i)
    expect(status).toHaveTextContent("TypeError: you can't add a string and a number.")
    expect(events[0]).toMatchObject({ correct: false })
  })
})

describe('nothing a question relies on is hidden', () => {
  const given = { 'Already set for you': 'device = "spine2"\nasn = 65001' }
  const note = '<p>No quotes makes a <b>number</b>.</p>'

  it('another way shows the starting values, the rules and what the reference gives', () => {
    play([{ ...another, given, note, result: "msg = 'spine2 uses AS65001'" }, code])
    expect(screen.getByRole('figure', { name: 'Already set for you' })).toHaveTextContent('asn = 65001')
    expect(screen.getByRole('complementary', { name: 'Good to know' })).toHaveTextContent('No quotes makes a number.')
    expect(screen.getByText("msg = 'spine2 uses AS65001'")).toBeInTheDocument()
  })

  it.each<Step>([
    { id: 'p', type: 'predict', prompt: 'P', code: 'print(asn)', options: ['1', '2'], answer: 0 },
    { id: 't', type: 'tap_fill', prompt: 'T', code: '{0}(asn)', tokens: ['print'], answer: ['print'] },
    { id: 'r', type: 'reorder', prompt: 'R', lines: ['a = asn', 'print(a)'] },
    { id: 's', type: 'spot_bug', prompt: 'S', code: 'print(asm)', bug_line: 0, fixed_line: 'print(asn)', explanation: 'typo' },
    code,
  ])('$type shows them too', (step) => {
    play([{ ...step, given, note } as Step])
    expect(screen.getByRole('figure', { name: 'Already set for you' })).toHaveTextContent('asn = 65001')
    expect(screen.getByRole('complementary', { name: 'Good to know' })).toBeInTheDocument()
  })
})

describe('other solutions card', () => {
  it('after a code step passes, shows your answer next to other correct ones', async () => {
    play([code])
    expect(screen.queryByText('x = 2 - 1')).not.toBeInTheDocument()
    await userEvent.clear(screen.getByRole('textbox', { name: /your code/i }))
    await userEvent.type(screen.getByRole('textbox', { name: /your code/i }), 'x = 1')
    await userEvent.click(screen.getByRole('button', { name: /^check$/i }))
    const card = await screen.findByRole('region', { name: /other ways to write it/i })
    expect(within(card).getByText('x = 1')).toBeInTheDocument()
    expect(within(card).getByText('x = 2 - 1')).toBeInTheDocument()
    expect(within(card).getByText('x = int("1")')).toBeInTheDocument()
  })
})

describe('rewrite card', () => {
  it('starts from the old answer and, once passed, shows before and after with when to use which', async () => {
    play([{ ...code, starter: 'x = 0 + 1', alternatives: [], when_to_use: 'Pick the short one.' }])
    const editor = screen.getByRole('textbox', { name: /your code/i })
    expect(editor).toHaveValue('x = 0 + 1')
    expect(screen.queryByText('Pick the short one.')).not.toBeInTheDocument()
    await userEvent.clear(editor)
    await userEvent.type(editor, 'x = 1')
    await userEvent.click(screen.getByRole('button', { name: /^check$/i }))
    const card = await screen.findByRole('region', { name: /before and after/i })
    expect(within(card).getByRole('figure', { name: /before/i })).toHaveTextContent('x = 0 + 1')
    expect(within(card).getByRole('figure', { name: /yours/i })).toHaveTextContent('x = 1')
    expect(card).toHaveTextContent('Pick the short one.')
  })
})
