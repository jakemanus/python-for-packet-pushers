import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { Lab } from '../course/course'
import type { ProgressEvent } from '../engine/engine'
import type { RunInput, RunResult } from '../runner/protocol'
import { LabPlayer } from './LabPlayer'

const lab: Lab = {
  id: 'lab-bgp', title: 'BGP summary: find the sick peers',
  prompt: '<p>Write <code>parse_bgp(text)</code>.</p>',
  files: { 'bgp.txt': '10.1.1.4 4 65101 Active\n' },
  starter: 'def parse_bgp(text):\n    return {}\n', solution: 'def parse_bgp(text):\n    return {"10.1.1.4": "Active"}\n',
  checks: 'check("peers", parse_bgp(open("bgp.txt").read()), {"10.1.1.4": "Active"})\n',
  hints: ['Not every line is a neighbor.', 'Use ipaddress.ip_address()'],
}
const pass: RunResult = { ok: true, stdout: '', error: null, checks: [] }
const fail: RunResult = { ok: false, stdout: '', error: null, checks: [{ name: 'peers', passed: false, got: '{}', expected: "{'10.1.1.4': 'Active'}" }] }

function setup(results: RunResult[], ticketDay?: string) {
  const events: ProgressEvent[] = []
  const inputs: RunInput[] = []
  const onDone = vi.fn()
  const runner = { run: vi.fn(async (input: RunInput) => (inputs.push(input), results.shift()!)) }
  render(
    <LabPlayer lab={lab} ticketDay={ticketDay} runner={runner} record={(e) => { events.push(e) }} onDone={onDone} onExit={() => {}} clock={() => new Date('2026-12-21T15:00:00Z')} />,
  )
  return { events, inputs, onDone }
}
const click = (name: RegExp) => userEvent.click(screen.getByRole('button', { name }))

describe('a boss lab', () => {
  it('shows the brief and every file it works on', () => {
    setup([])
    expect(screen.getByRole('heading', { name: lab.title })).toBeInTheDocument()
    expect(screen.getByText('parse_bgp(text)')).toBeInTheDocument()
    expect(screen.getByText('bgp.txt')).toBeInTheDocument()
    expect(screen.getByText(/10\.1\.1\.4 4 65101 Active/)).toBeInTheDocument()
    expect(screen.getByRole('textbox', { name: /your code/i })).toHaveValue(lab.starter)
  })

  it('runs your code against the checks with the lab files, and says what failed', async () => {
    const { inputs, events } = setup([fail])
    await click(/run checks/i)
    expect(inputs[0]).toEqual({ code: lab.starter, checks: lab.checks, files: lab.files })
    expect(screen.getByText(/1 check failed/i)).toBeInTheDocument()
    expect(events).toEqual([])
  })

  it('clearing it records the lab once, then goes back to the map', async () => {
    const { events, onDone } = setup([pass])
    await click(/run checks/i)
    expect(screen.getByText(/lab cleared/i)).toBeInTheDocument()
    expect(events).toEqual([expect.objectContaining({ type: 'lab_completed', labId: 'lab-bgp', at: '2026-12-21T15:00:00.000Z' })])
    expect(events[0]).not.toHaveProperty('help')
    await click(/back to the map/i)
    expect(onDone).toHaveBeenCalled()
  })

  it('gives hints one at a time, and the answer only after a real try, for half XP', async () => {
    const { events } = setup([fail, pass])
    expect(screen.queryByRole('button', { name: /show answer/i })).not.toBeInTheDocument()
    await click(/hint \(2 left\)/i)
    expect(screen.getByText('Not every line is a neighbor.')).toBeInTheDocument()
    expect(screen.queryByText('Use ipaddress.ip_address()')).not.toBeInTheDocument()
    await click(/run checks/i)
    await click(/show answer/i)
    expect(screen.getByText(/return \{"10\.1\.1\.4": "Active"\}/, { selector: 'pre' })).toBeInTheDocument()
    await click(/run checks/i)
    expect(events).toEqual([expect.objectContaining({ type: 'lab_completed', help: 'answer' })])
  })
})

describe('the daily incident ticket', () => {
  it('plays like a lab but is recorded against its day', async () => {
    const { events } = setup([pass], '2026-12-24')
    expect(screen.getByText('Incident ticket')).toBeInTheDocument()
    await click(/run checks/i)
    expect(screen.getByText(/ticket closed/i)).toBeInTheDocument()
    expect(events).toEqual([expect.objectContaining({ type: 'incident_completed', incidentId: 'lab-bgp', day: '2026-12-24' })])
  })
})
