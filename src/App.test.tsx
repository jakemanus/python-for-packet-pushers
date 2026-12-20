import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import App from './App'
import type { Course } from './course/course'
import { MemoryStore } from './store/store'

const course: Course = {
  version: 1,
  harness: '',
  units: [
    {
      id: 'access', title: 'Access', host: 'acc-01', labs: [],
      lessons: [
        { id: 'acc-l01', title: 'Print and variables', minutes: 5, steps: [] },
        { id: 'acc-l02', title: 'Clean up a line of text', minutes: 6, steps: [] },
      ],
    },
    { id: 'distribution', title: 'Distribution', host: 'dist-01', labs: [], lessons: [] },
  ],
}

const fakeRunner = () => ({ run: async () => ({ ok: true, stdout: '', error: null, checks: [] }) })

describe('App', () => {
  it('shows the app name', async () => {
    render(<App load={async () => course} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} />)
    expect(screen.getByRole('heading', { name: /python for packet pushers/i })).toBeInTheDocument()
  })

  it('draws every unit from the course as a device on the skill map', async () => {
    render(<App load={async () => course} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} />)
    const map = await screen.findByRole('list', { name: /skill map/i })
    expect(within(map).getByRole('button', { name: /access/i })).toBeInTheDocument()
    expect(within(map).getByRole('button', { name: /distribution/i })).toBeInTheDocument()
  })

  it('lists the lessons of the first unit and offers to start the first one', async () => {
    render(<App load={async () => course} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} />)
    expect(await screen.findByText('Print and variables')).toBeInTheDocument()
    expect(screen.getByText('Clean up a line of text')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /start: print and variables/i })).toBeInTheDocument()
  })

  it('says what went wrong when the course cannot load', async () => {
    render(<App load={async () => { throw new Error('course.json: 404') }} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} />)
    expect(await screen.findByRole('alert')).toHaveTextContent(/couldn't load the lessons/i)
  })

  it('picks up where you left off: done lessons, XP and the next lesson', async () => {
    const store = new MemoryStore()
    await store.append({ id: 'e1', type: 'lesson_completed', at: '2026-12-20T15:00:00Z', lessonId: 'acc-l01' })
    render(<App load={async () => course} openStore={async () => store} makeRunner={fakeRunner} />)
    expect(await screen.findByRole('button', { name: /continue: clean up a line of text/i })).toBeInTheDocument()
    expect(screen.getByText(/10 XP/)).toBeInTheDocument()
    expect(screen.getByRole('listitem', { name: /print and variables, done/i })).toBeInTheDocument()
  })

  it('brings the link up when a unit is finished', async () => {
    const store = new MemoryStore()
    await store.append({ id: 'e1', type: 'lesson_completed', at: '2026-12-20T15:00:00Z', lessonId: 'acc-l01' })
    await store.append({ id: 'e2', type: 'lesson_completed', at: '2026-12-20T15:10:00Z', lessonId: 'acc-l02' })
    render(<App load={async () => course} openStore={async () => store} makeRunner={fakeRunner} />)
    expect(await screen.findByText(/Gi0\/1 up/)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /access, done/i })).toBeInTheDocument()
  })
})

describe('App: playing a lesson', () => {
  const playable: Course = {
    ...course,
    units: [
      {
        ...course.units[0],
        lessons: [
          {
            id: 'acc-l01', title: 'Print and variables', minutes: 5,
            steps: [{ id: 'c1', type: 'code', prompt: 'Go', starter: 'x = 0', solution: 'x = 1', checks: '', hints: [], alternatives: [] }],
          },
          course.units[0].lessons[1],
        ],
      },
      course.units[1],
    ],
  }
  const pass = { ok: true, stdout: '', error: null, checks: [] }

  it('opens the next lesson, saves what you did, and comes back with it marked done', async () => {
    const store = new MemoryStore()
    const harnesses: string[] = []
    const makeRunner = (h: string) => {
      harnesses.push(h)
      return { run: async () => pass }
    }
    render(<App load={async () => ({ ...playable, harness: 'H' })} openStore={async () => store} makeRunner={makeRunner} />)
    await userEvent.click(await screen.findByRole('button', { name: /start: print and variables/i }))
    await userEvent.click(screen.getByRole('button', { name: /check/i }))
    await userEvent.click(await screen.findByRole('button', { name: /finish lesson/i }))
    expect(await screen.findByRole('button', { name: /continue: clean up a line of text/i })).toBeInTheDocument()
    expect(screen.getByRole('listitem', { name: 'Print and variables, done' })).toBeInTheDocument()
    expect((await store.all()).map((e) => e.type)).toEqual(['step_answered', 'lesson_completed'])
    expect(harnesses).toEqual(['H'])
  })
})

describe('App: daily goal and streak', () => {
  const noon = () => new Date('2026-12-20T18:00:00Z')
  const tz = 'America/Chicago'

  it('asks a new learner to pick a daily goal, then shows today against it', async () => {
    const store = new MemoryStore()
    render(<App load={async () => course} openStore={async () => store} makeRunner={fakeRunner} clock={noon} timeZone={tz} />)
    const picker = await screen.findByRole('group', { name: /daily goal/i })
    await userEvent.click(within(picker).getByRole('button', { name: /casual/i }))
    expect(screen.queryByRole('group', { name: /daily goal/i })).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: /0 of 20 XP today/i })).toBeInTheDocument()
    expect((await store.all()).map((e) => e.type)).toEqual(['goal_set'])
  })

  it('shows the streak, and tapping today reopens the goal picker to change it', async () => {
    const store = new MemoryStore()
    await store.append({ id: 'g', type: 'goal_set', at: '2026-12-18T18:00:00Z', goal: 20 })
    for (const [i, d] of ['2026-12-19T18:00:00Z', '2026-12-20T17:00:00Z'].entries()) {
      for (const k of [0, 1])
        await store.append({ id: `s${i}${k}`, type: 'step_answered', at: d, lessonId: 'acc-l01', stepId: `x${k}`, kind: 'code', correct: true, firstTry: false })
    }
    render(<App load={async () => course} openStore={async () => store} makeRunner={fakeRunner} clock={noon} timeZone={tz} />)
    expect(await screen.findByText(/2 day streak/i)).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: /20 of 20 XP today/i }))
    await userEvent.click(within(screen.getByRole('group', { name: /daily goal/i })).getByRole('button', { name: /serious/i }))
    expect(screen.getByRole('button', { name: /20 of 80 XP today/i })).toBeInTheDocument()
  })
})
