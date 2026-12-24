// Exporting data and deleting the account, through the whole app.
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import App from '../App'
import type { Course } from '../course/course'
import { MemoryStore } from '../store/store'
import { FakeReminders } from '../reminders/testing'
import { FakeAccount } from './testing'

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
      profile: { xp: 10, rank: 'NOC Tech', daily_goal: 40, streak: 0, streak_counts: 'days', lessons_done: ['acc-l01'], labs_done: [] },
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

  it('a signed-in export has the reminders set on all their devices', async () => {
    const account = new FakeAccount()
    account.remindersHere = new FakeReminders({ status: 'on', at: '19:00' })
    account.signIn('learner@example.com')
    const { saved } = await open(account)
    await exportData()
    await waitFor(() => expect(saved).toHaveLength(1))
    expect(saved[0].data.reminders).toEqual([{ at: '19:00', time_zone: 'America/Chicago' }])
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
