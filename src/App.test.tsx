import { act, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import App from './App'
import type { Course } from './course/course'
import { MemoryStore } from './store/store'
import { FakeAccount } from './account/testing'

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
    while (screen.queryByRole('dialog')) await userEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: /continue/i }))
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

describe('App: celebrations and profile', () => {
  const noon = () => new Date('2026-12-20T18:00:00Z')
  const tz = 'America/Chicago'
  const code = { id: 'c', type: 'code' as const, prompt: 'Go', starter: '', solution: '', checks: '', hints: [], alternatives: [] }
  const twoLessons: Course = {
    version: 1, harness: '',
    units: [
      {
        id: 'access', title: 'Access', host: 'acc-01', labs: [],
        lessons: [
          { id: 'acc-l01', title: 'Print and variables', minutes: 5, steps: [{ ...code, id: 'c1' }] },
          { id: 'acc-l02', title: 'Clean up a line of text', minutes: 6, steps: [{ ...code, id: 'c2' }] },
        ],
      },
      { id: 'distribution', title: 'Distribution', host: 'dist-01', labs: [], lessons: [] },
    ],
  }
  const seed = async (store: MemoryStore, xp: number) => {
    await store.append({ id: 'g', type: 'goal_set', at: '2026-12-01T18:00:00Z', goal: 20 })
    for (let i = 0; i < xp / 10; i++)
      await store.append({ id: `x${i}`, type: 'step_answered', at: '2026-12-01T18:00:00Z', lessonId: 'acc-l01', stepId: `x${i}`, kind: 'code', correct: true, firstTry: false })
  }
  const finishNext = async () => {
    await userEvent.click(await screen.findByRole('button', { name: /^(start|continue):/i }))
    await userEvent.click(screen.getByRole('button', { name: /check/i }))
    await userEvent.click(await screen.findByRole('button', { name: /finish lesson/i }))
  }

  it('finishing a lesson celebrates it with the XP earned, and hitting the goal too', async () => {
    const store = new MemoryStore()
    await seed(store, 0)
    render(<App load={async () => twoLessons} openStore={async () => store} makeRunner={fakeRunner} clock={noon} timeZone={tz} />)
    await finishNext()
    const done = await screen.findByRole('dialog', { name: /lesson complete/i })
    expect(done).toHaveTextContent('+25 XP') // 15 first-try code step + 10 lesson bonus
    await userEvent.click(within(done).getByRole('button', { name: /continue/i }))
    const goal = screen.getByRole('dialog', { name: /daily goal hit/i })
    await userEvent.click(within(goal).getByRole('button', { name: /continue/i }))
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: /continue: clean up a line of text/i })).toBeInTheDocument()
  })

  it('a promotion gets its own full-screen moment', async () => {
    const store = new MemoryStore()
    await seed(store, 480)
    await store.append({ id: 'l1', type: 'lesson_completed', at: '2026-12-01T18:00:00Z', lessonId: 'acc-l01' })
    render(<App load={async () => twoLessons} openStore={async () => store} makeRunner={fakeRunner} clock={noon} timeZone={tz} />)
    await finishNext() // finishes Access and passes 500 XP
    await userEvent.click(within(await screen.findByRole('dialog', { name: /lesson complete/i })).getByRole('button', { name: /continue/i }))
    await userEvent.click(within(screen.getByRole('dialog', { name: /daily goal hit/i })).getByRole('button', { name: /continue/i }))
    expect(screen.getByRole('dialog', { name: /promoted to network engineer/i })).toBeInTheDocument()
  })

  it('opens the profile from home and comes back', async () => {
    const store = new MemoryStore()
    await seed(store, 40)
    render(<App load={async () => twoLessons} openStore={async () => store} makeRunner={fakeRunner} clock={noon} timeZone={tz} />)
    await userEvent.click(await screen.findByRole('button', { name: /profile/i }))
    expect(screen.getByRole('heading', { name: 'NOC Tech' })).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: /back/i }))
    expect(screen.getByRole('list', { name: /skill map/i })).toBeInTheDocument()
  })
})

describe('App: daily review', () => {
  const noon = () => new Date('2026-12-20T18:00:00Z')
  const tz = 'America/Chicago'
  const tap = {
    id: 'p1', type: 'predict' as const, prompt: 'What prints?', code: 'print(1)', options: ['1', '2'], answer: 0, setup: '',
  }
  const withSteps: Course = {
    version: 1, harness: '',
    units: [
      {
        id: 'access', title: 'Access', host: 'acc-01', labs: [],
        lessons: [{ id: 'acc-l01', title: 'Print and variables', minutes: 5, steps: [tap, { id: 'c1', type: 'code', prompt: 'Go', starter: '', solution: '', checks: '', hints: [], alternatives: [] }] }],
      },
    ],
  }

  it('offers yesterday\'s missed step as review, records the answer and the 15 XP session', async () => {
    const store = new MemoryStore()
    await store.append({ id: 'g', type: 'goal_set', at: '2026-12-18T18:00:00Z', goal: 20 })
    await store.append({ id: 'w', type: 'step_answered', at: '2026-12-19T18:00:00Z', lessonId: 'acc-l01', stepId: 'p1', kind: 'tap', correct: false, firstTry: true })
    render(<App load={async () => withSteps} openStore={async () => store} makeRunner={fakeRunner} clock={noon} timeZone={tz} />)
    await userEvent.click(await screen.findByRole('button', { name: /review: 1 card/i }))
    await userEvent.click(screen.getByRole('button', { name: '1' }))
    await userEvent.click(screen.getByRole('button', { name: /^check$/i }))
    await userEvent.click(screen.getByRole('button', { name: /finish lesson/i }))
    const done = await screen.findByRole('dialog', { name: /review done/i })
    expect(done).toHaveTextContent('+15 XP')
    const types = (await store.all()).map((e) => e.type)
    // the test clock is frozen, so both events share a timestamp: check what was saved, not its order
    expect(types.filter((t) => t.startsWith('review_')).sort()).toEqual(['review_answered', 'review_session_completed'])
    await userEvent.click(within(done).getByRole('button', { name: /continue/i }))
    expect(screen.queryByRole('button', { name: /review:/i })).not.toBeInTheDocument()
  })
})

describe('App: test-out quiz', () => {
  const q = (id: string) => ({ id, type: 'predict' as const, prompt: `Question ${id}`, code: 'print(1)', options: ['1', '2'], answer: 0 })
  const withQuiz: Course = {
    ...course,
    units: [{ ...course.units[0], quiz: ['a', 'b', 'c', 'd', 'e'].map(q) }, course.units[1]],
  }
  const take = async (picks: string[]) => {
    await userEvent.click(await screen.findByRole('button', { name: /test out of access/i }))
    for (const [i, pick] of picks.entries()) {
      await userEvent.click(screen.getByRole('button', { name: pick }))
      await userEvent.click(screen.getByRole('button', { name: /^check$/i }))
      await userEvent.click(screen.getByRole('button', { name: i === picks.length - 1 ? /finish quiz/i : /continue/i }))
    }
  }

  it('passing skips the unit: its lessons are done and the next unit opens', async () => {
    const store = new MemoryStore()
    render(<App load={async () => withQuiz} openStore={async () => store} makeRunner={fakeRunner} />)
    await take(['1', '1', '1', '1', '2'])
    const dialog = screen.getByRole('dialog', { name: /tested out of access/i })
    expect(dialog).toHaveTextContent(/4 of 5 right/i)
    await userEvent.click(within(dialog).getByRole('button', { name: /continue/i }))
    while (screen.queryByRole('dialog')) await userEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: /continue/i }))
    expect(screen.getByRole('button', { name: /access, done/i })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /test out of/i })).not.toBeInTheDocument()
    expect((await store.all()).at(-1)).toMatchObject({ type: 'unit_tested_out', unitId: 'access' })
  })

  it('a fail says how close you were and changes nothing but XP', async () => {
    const store = new MemoryStore()
    render(<App load={async () => withQuiz} openStore={async () => store} makeRunner={fakeRunner} />)
    await take(['1', '1', '1', '2', '2'])
    const dialog = screen.getByRole('dialog', { name: /not this time/i })
    expect(dialog).toHaveTextContent(/3 of 5 right/i)
    await userEvent.click(within(dialog).getByRole('button', { name: /continue/i }))
    expect(screen.getByRole('button', { name: /start: print and variables/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /test out of access/i })).toBeInTheDocument()
    expect((await store.all()).map((e) => e.type)).not.toContain('unit_tested_out')
  })
})

describe('App: accounts and sync', () => {
  const done = (id: string, lessonId: string, at = '2026-12-20T15:00:00Z') => ({ id, type: 'lesson_completed' as const, at, lessonId })
  const openProfile = async () => userEvent.click(await screen.findByRole('button', { name: /profile:/i }))

  it('a guest asks for a sign-in link by email from the profile', async () => {
    const account = new FakeAccount()
    render(<App load={async () => course} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} account={account} />)
    await openProfile()
    await userEvent.type(screen.getByRole('textbox', { name: /email/i }), 'jake@example.com')
    await userEvent.click(screen.getByRole('button', { name: /email me a sign-in link/i }))
    expect(account.linksSent).toEqual(['jake@example.com'])
    expect(await screen.findByText(/check your email/i)).toHaveTextContent('jake@example.com')
  })

  it('signing in merges guest progress up and the account\'s progress down', async () => {
    const account = new FakeAccount()
    await account.cloud.append(done('pc', 'acc-l02', '2026-12-19T15:00:00Z'))
    const store = new MemoryStore()
    await store.append(done('phone', 'acc-l01'))
    render(<App load={async () => course} openStore={async () => store} makeRunner={fakeRunner} account={account} />)
    expect(await screen.findByRole('listitem', { name: /print and variables, done/i })).toBeInTheDocument()
    act(() => account.signIn('jake@example.com'))
    expect(await screen.findByRole('listitem', { name: /clean up a line of text, done/i })).toBeInTheDocument()
    expect((await account.cloud.all()).map((e) => e.id)).toEqual(['pc', 'phone'])
    expect((await store.all()).map((e) => e.id)).toEqual(['pc', 'phone'])
  })

  it('a signed-in learner syncs on opening the app, and new progress goes up as it happens', async () => {
    const account = new FakeAccount()
    account.signIn('jake@example.com')
    await account.cloud.append(done('pc', 'acc-l01'))
    render(<App load={async () => course} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} account={account} />)
    expect(await screen.findByRole('listitem', { name: /print and variables, done/i })).toBeInTheDocument()
    const picker = await screen.findByRole('group', { name: /daily goal/i })
    await userEvent.click(within(picker).getByRole('button', { name: /casual/i }))
    await waitFor(async () => expect((await account.cloud.all()).map((e) => e.type)).toContain('goal_set'))
  })

  it('progress made offline goes up when the connection comes back', async () => {
    const account = new FakeAccount()
    account.signIn('jake@example.com')
    account.offline = true
    const store = new MemoryStore()
    render(<App load={async () => course} openStore={async () => store} makeRunner={fakeRunner} account={account} />)
    const picker = await screen.findByRole('group', { name: /daily goal/i })
    await userEvent.click(within(picker).getByRole('button', { name: /casual/i }))
    expect(await account.cloud.all()).toEqual([]) // couldn't reach it
    account.offline = false
    act(() => void window.dispatchEvent(new Event('online')))
    await waitFor(async () => expect((await account.cloud.all()).map((e) => e.type)).toEqual(['goal_set']))
  })

  it('the profile shows who is signed in, and signing out keeps progress on the device', async () => {
    const account = new FakeAccount()
    account.signIn('jake@example.com')
    const store = new MemoryStore()
    await store.append(done('a', 'acc-l01'))
    render(<App load={async () => course} openStore={async () => store} makeRunner={fakeRunner} account={account} />)
    await openProfile()
    expect(screen.getByText(/signed in as jake@example.com/i)).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: /sign out/i }))
    expect(await screen.findByRole('button', { name: /email me a sign-in link/i })).toBeInTheDocument()
    expect(await store.all()).toHaveLength(1)
  })
})

describe('App: Google sign-in', () => {
  const openProfile = async () => userEvent.click(await screen.findByRole('button', { name: /profile:/i }))

  it('offers Continue with Google when it is switched on', async () => {
    const account = Object.assign(new FakeAccount(), { google: true })
    render(<App load={async () => course} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} account={account} />)
    await openProfile()
    await userEvent.click(await screen.findByRole('button', { name: /continue with google/i }))
    expect(account.googleStarted).toBe(1)
  })

  it('hides the Google button when Google is not set up, leaving the emailed link', async () => {
    render(<App load={async () => course} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} account={new FakeAccount()} />)
    await openProfile()
    expect(await screen.findByRole('button', { name: /email me a sign-in link/i })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /continue with google/i })).not.toBeInTheDocument()
  })
})

describe('App: boss labs', () => {
  const lab = (id: string, title: string) => ({
    id, title, prompt: `<p>Do ${title}</p>`, files: { 'status.txt': 'Et1 up\n' }, starter: 'x = 0', solution: 'x = 1', checks: '', hints: [],
  })
  const withLabs: Course = {
    ...course,
    units: [course.units[0], { id: 'automation', title: 'Automation', host: 'auto-01', lessons: [], labs: [lab('lab-a', 'Interface status'), lab('lab-b', 'BGP summary')] }],
  }
  const accessDone = async (store: MemoryStore) => {
    await store.append({ id: 'e1', type: 'lesson_completed', at: '2026-12-20T15:00:00Z', lessonId: 'acc-l01' })
    await store.append({ id: 'e2', type: 'lesson_completed', at: '2026-12-20T15:10:00Z', lessonId: 'acc-l02' })
    await store.append({ id: 'e3', type: 'goal_set', at: '2026-12-20T15:10:00Z', goal: 80 })
  }

  it('the labs stay locked until the unit below is done', async () => {
    render(<App load={async () => withLabs} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} />)
    await userEvent.click(await screen.findByRole('button', { name: /automation, locked/i }))
    expect(screen.getByText(/finish access to unlock/i)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /interface status/i })).not.toBeInTheDocument()
  })

  it('once open, offers the next lab; clearing it saves the lab, celebrates +50 XP and moves on', async () => {
    const store = new MemoryStore()
    await accessDone(store)
    render(<App load={async () => withLabs} openStore={async () => store} makeRunner={fakeRunner} clock={() => new Date('2026-12-21T15:00:00Z')} />)
    await userEvent.click(await screen.findByRole('button', { name: /boss lab: interface status/i }))
    expect(screen.getByText('status.txt')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: /run checks/i }))
    await userEvent.click(await screen.findByRole('button', { name: /back to the map/i }))
    const dialog = screen.getByRole('dialog', { name: /lab cleared/i })
    expect(dialog).toHaveTextContent(/\+50 XP/)
    while (screen.queryByRole('dialog')) await userEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: /continue/i }))
    expect((await store.all()).at(-1)).toMatchObject({ type: 'lab_completed', labId: 'lab-a' })
    expect(screen.getByRole('listitem', { name: /interface status, cleared/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /boss lab: bgp summary/i })).toBeInTheDocument()
  })
})

describe('App: your data', () => {
  const done = (id: string, lessonId: string, at = '2026-12-20T15:00:00Z') => ({ id, type: 'lesson_completed' as const, at, lessonId })
  const openProfile = async () => userEvent.click(await screen.findByRole('button', { name: /profile:/i }))
  const clock = () => new Date('2026-12-20T18:00:00Z')
  /** Opens the app on the profile; `saved` collects the files it hands to the device. */
  const open = async (account: FakeAccount | null, store = new MemoryStore()) => {
    const saved: { name: string; data: Record<string, unknown> }[] = []
    render(
      <App
        load={async () => course} openStore={async () => store} makeRunner={fakeRunner} account={account} clock={clock} timeZone="America/New_York"
        saveFile={(name, text) => void saved.push({ name, data: JSON.parse(text) })}
      />,
    )
    await openProfile()
    return { saved, store }
  }
  const exportData = () => userEvent.click(screen.getByRole('button', { name: /export my data/i }))

  it('a guest exports the full event log and their profile', async () => {
    const store = new MemoryStore()
    await store.append(done('a', 'acc-l01'))
    await store.append({ id: 'g', type: 'goal_set', at: '2026-12-20T15:01:00Z', goal: 40 })
    const { saved } = await open(null, store)
    await exportData()
    await waitFor(() => expect(saved).toHaveLength(1))
    expect(saved[0].name).toBe('python-for-packet-pushers-2026-12-20.json')
    expect(saved[0].data).toEqual({
      app: 'Python for Packet Pushers',
      exported_at: '2026-12-20T18:00:00.000Z',
      account: null,
      profile: { xp: 10, rank: 'NOC Tech', daily_goal: 40, streak: 0, lessons_done: ['acc-l01'], labs_done: [] },
      events: await store.all(),
    })
  })

  it('a signed-in export has the account details and progress made on other devices', async () => {
    const account = new FakeAccount()
    account.signIn('learner@example.com')
    const { saved } = await open(account)
    await account.cloud.append(done('pc', 'acc-l02')) // since this device last synced
    await exportData()
    await waitFor(() => expect(saved).toHaveLength(1))
    expect(saved[0].data.account).toMatchObject({ email: 'learner@example.com' })
    expect(saved[0].data.events).toEqual([done('pc', 'acc-l02')])
    expect(saved[0].data.profile).toMatchObject({ lessons_done: ['acc-l02'] })
  })

  it('an export made offline says it only has what is on this device', async () => {
    const account = new FakeAccount()
    account.signIn('learner@example.com')
    account.offline = true
    const { saved } = await open(account)
    await exportData()
    expect(await screen.findByText(/only the progress on this device/i)).toBeInTheDocument()
    expect(saved).toHaveLength(1)
  })

  it('deleting the account asks first, then signs out and keeps progress on the device', async () => {
    const account = new FakeAccount()
    account.signIn('learner@example.com')
    const store = new MemoryStore()
    await store.append(done('a', 'acc-l01'))
    await open(account, store)
    await userEvent.click(screen.getByRole('button', { name: /delete my account/i }))
    expect(account.deleted).toBe(false)
    await userEvent.click(screen.getByRole('button', { name: /delete for good/i }))
    expect(await screen.findByText(/your account is deleted/i)).toBeInTheDocument()
    expect(account.deleted).toBe(true)
    expect(screen.getByRole('button', { name: /email me a sign-in link/i })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /delete my account/i })).not.toBeInTheDocument()
    expect(await store.all()).toHaveLength(1)
  })

  it('backing out of deleting changes nothing', async () => {
    const account = new FakeAccount()
    account.signIn('learner@example.com')
    await open(account)
    await userEvent.click(screen.getByRole('button', { name: /delete my account/i }))
    await userEvent.click(screen.getByRole('button', { name: /keep my account/i }))
    expect(screen.queryByRole('button', { name: /delete for good/i })).not.toBeInTheDocument()
    expect(account.deleted).toBe(false)
  })

  it('says so when the account could not be deleted, and stays signed in', async () => {
    const account = new FakeAccount()
    account.signIn('learner@example.com')
    await open(account)
    account.offline = true
    await userEvent.click(screen.getByRole('button', { name: /delete my account/i }))
    await userEvent.click(screen.getByRole('button', { name: /delete for good/i }))
    expect(await screen.findByRole('alert')).toHaveTextContent(/wasn't deleted/i)
    expect(screen.getByText(/signed in as learner@example.com/i)).toBeInTheDocument()
  })

  it('a guest has no account to delete', async () => {
    await open(new FakeAccount())
    expect(screen.queryByRole('button', { name: /delete my account/i })).not.toBeInTheDocument()
  })

  it('links to the privacy page from the home screen and the profile', async () => {
    render(<App load={async () => course} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} />)
    expect(await screen.findByRole('link', { name: /privacy/i })).toHaveAttribute('href', '/privacy.html')
    await openProfile()
    expect(screen.getByRole('link', { name: /privacy/i })).toHaveAttribute('href', '/privacy.html')
  })
})

describe('App: daily incident ticket', () => {
  const ticket = (id: string, title: string) => ({
    id, title, prompt: `<p>Do ${title}</p>`, files: {}, starter: 'x = 0', solution: 'x = 1', checks: '', hints: [],
  })
  const withTickets: Course = { ...course, incidents: [ticket('inc-a', 'Ports down'), ticket('inc-b', 'Fan failure')], incidents_unlock_after: 'access' }
  const tz = 'America/Chicago'
  const show = (store: MemoryStore, clock: () => Date) =>
    render(<App load={async () => withTickets} openStore={async () => store} makeRunner={fakeRunner} clock={clock} timeZone={tz} />)
  const accessDone = async (store: MemoryStore) => {
    for (const l of ['acc-l01', 'acc-l02']) await store.append({ id: l, type: 'lesson_completed', at: '2026-12-20T15:00:00Z', lessonId: l })
    await store.append({ id: 'g', type: 'goal_set', at: '2026-12-20T15:10:00Z', goal: 80 })
  }

  it('says what opens it while it is locked', async () => {
    show(new MemoryStore(), () => new Date('2026-12-24T18:00:00Z'))
    const card = await screen.findByRole('region', { name: /incident ticket/i })
    expect(card).toHaveTextContent(/finish access/i)
    expect(within(card).queryByRole('button')).not.toBeInTheDocument()
  })

  it('closing it pays 25 XP, and a different ticket opens the next day', async () => {
    const store = new MemoryStore()
    await accessDone(store)
    const first = show(store, () => new Date('2026-12-24T18:00:00Z'))
    const card = await screen.findByRole('region', { name: /incident ticket/i })
    const title = within(card).getByRole('heading').textContent
    await userEvent.click(within(card).getByRole('button', { name: /open ticket/i }))
    await userEvent.click(screen.getByRole('button', { name: /run checks/i }))
    await userEvent.click(await screen.findByRole('button', { name: /back to the map/i }))
    const dialog = screen.getByRole('dialog', { name: /ticket closed/i })
    expect(dialog).toHaveTextContent('+25 XP')
    await userEvent.click(within(dialog).getByRole('button', { name: /continue/i }))
    const closed = screen.getByRole('region', { name: /incident ticket/i })
    expect(closed).toHaveTextContent(/closed/i)
    expect(within(closed).queryByRole('button')).not.toBeInTheDocument()
    expect(await store.all()).toContainEqual(expect.objectContaining({ type: 'incident_completed', day: '2026-12-24' }))
    first.unmount()

    show(store, () => new Date('2026-12-25T18:00:00Z'))
    const tomorrow = await screen.findByRole('region', { name: /incident ticket/i })
    expect(within(tomorrow).getByRole('heading').textContent).not.toBe(title)
    expect(within(tomorrow).getByRole('button', { name: /open ticket/i })).toBeInTheDocument()
  })
})
