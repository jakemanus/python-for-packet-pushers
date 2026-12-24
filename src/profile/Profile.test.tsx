import { render, screen, within } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { Profile } from './Profile'

const base = {
  xp: 620,
  rank: { name: 'Network Engineer', next: { name: 'Senior Network Engineer', xp: 1500, unit: 'distribution', labs: 0 } },
  lessonsDone: 7,
  labsDone: 0,
  units: [
    { id: 'access', title: 'Access' },
    { id: 'distribution', title: 'Distribution' },
  ],
  daily: {
    goal: 40, today: { xp: 10, goal: 40, met: false }, streak: 4, freezes: 1,
    goalDays: ['2026-12-15', '2026-12-17'], frozenDays: [], repairedOn: [],
    xpByDay: { '2026-12-15': 50, '2026-12-17': 45, '2026-12-20': 10 },
    mode: 'daily' as const, week: { xp: 105, goal: 200, met: false, streak: 2 },
  },
  today: '2026-12-20',
  onPickGoal: vi.fn(),
  onPickMode: vi.fn(),
  onBack: vi.fn(),
}

describe('Profile', () => {
  it('shows streak, XP, lessons done and the current rank', () => {
    render(<Profile {...base} />)
    expect(screen.getByText('4 day streak')).toBeInTheDocument()
    expect(screen.getByText('620 XP')).toBeInTheDocument()
    expect(screen.getByText('7 lessons done')).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Network Engineer' })).toBeInTheDocument()
  })

  it('shows the weekly streak instead when that is the one you follow', () => {
    render(<Profile {...base} daily={{ ...base.daily, mode: 'weekly' }} />)
    expect(screen.getByText('2 week streak')).toBeInTheDocument()
    expect(screen.queryByText('4 day streak')).not.toBeInTheDocument()
  })

  it('lists every rank badge, earned or not, and what the next one needs', () => {
    render(<Profile {...base} />)
    const ranks = screen.getByRole('list', { name: /ranks/i })
    expect(within(ranks).getByRole('listitem', { name: 'NOC Tech, earned' })).toBeInTheDocument()
    expect(within(ranks).getByRole('listitem', { name: 'Network Engineer, earned' })).toBeInTheDocument()
    expect(within(ranks).getByRole('listitem', { name: 'Senior Network Engineer, not yet' })).toBeInTheDocument()
    expect(screen.getByText(/880 more XP and finish Distribution/i)).toBeInTheDocument()
  })

  it('leaves out ranks whose unit is not in the course yet', () => {
    render(<Profile {...base} />)
    expect(screen.queryByRole('listitem', { name: /automation engineer/i })).not.toBeInTheDocument()
  })

  it('at the top rank, says new ones come with new units', () => {
    render(<Profile {...base} rank={{ name: 'Senior Network Engineer', next: null }} />)
    expect(screen.getByText(/top rank for now/i)).toBeInTheDocument()
  })

  it('marks goal days on the activity calendar', () => {
    render(<Profile {...base} />)
    const cal = screen.getByRole('table', { name: /active days/i })
    expect(within(cal).getByRole('cell', { name: 'Dec 15, goal hit' })).toBeInTheDocument()
    expect(within(cal).getByRole('cell', { name: 'Dec 16' })).toBeInTheDocument()
    expect(within(cal).getByRole('cell', { name: 'Dec 20, today' })).toBeInTheDocument()
  })

  it('shows weekly totals', () => {
    render(<Profile {...base} />)
    const weeks = screen.getByRole('list', { name: /weekly xp/i })
    expect(within(weeks).getByRole('listitem', { name: 'Week of Dec 14: 105 XP' })).toBeInTheDocument()
  })
})
