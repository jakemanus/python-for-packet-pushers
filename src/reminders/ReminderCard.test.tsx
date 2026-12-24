// Setting the streak reminder from the profile, through the whole app.
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import App from '../App'
import { FakeAccount } from '../account/testing'
import type { Course } from '../course/course'
import { MemoryStore } from '../store/store'
import { FakeReminders } from './testing'

const course: Course = {
  version: 1, harness: '',
  units: [{ id: 'access', title: 'Access', host: 'acc-01', labs: [], lessons: [{ id: 'acc-l01', title: 'Print and variables', minutes: 5, steps: [] }] }],
}
const fakeRunner = () => ({ run: async () => ({ ok: true, stdout: '', error: null, checks: [] }) })

async function openProfile(reminders: FakeReminders, signedIn = true) {
  const account = new FakeAccount()
  account.remindersHere = reminders
  if (signedIn) account.signIn('learner@example.com')
  render(<App load={async () => course} openStore={async () => new MemoryStore()} makeRunner={fakeRunner} account={account} />)
  await userEvent.click(await screen.findByRole('button', { name: /profile:/i }))
  return account
}
const time = () => screen.findByRole('combobox', { name: /remind me at/i })

describe('the streak reminder', () => {
  it('starts off, suggests the evening, and turns on at the time picked', async () => {
    const reminders = new FakeReminders()
    await openProfile(reminders)
    expect(await time()).toHaveDisplayValue('7 PM')
    await userEvent.selectOptions(await time(), '8 PM')
    expect(reminders.current).toEqual({ status: 'off' }) // nothing until they ask for it
    await userEvent.click(screen.getByRole('button', { name: /turn on/i }))
    expect(await screen.findByRole('button', { name: /turn off/i })).toBeInTheDocument()
    expect(reminders.current).toEqual({ status: 'on', at: '20:00' })
  })

  it('once on, picking another time moves it, and it can be turned off', async () => {
    const reminders = new FakeReminders({ status: 'on', at: '19:00' })
    await openProfile(reminders)
    await userEvent.selectOptions(await time(), '7 AM')
    await waitFor(() => expect(reminders.current).toEqual({ status: 'on', at: '07:00' }))
    await userEvent.click(screen.getByRole('button', { name: /turn off/i }))
    expect(await screen.findByRole('button', { name: /turn on/i })).toBeInTheDocument()
    expect(reminders.current).toEqual({ status: 'off' })
  })

  it("closing the browser's question leaves it off, and says so", async () => {
    const reminders = new FakeReminders()
    reminders.answer = 'close'
    await openProfile(reminders)
    await userEvent.click(await screen.findByRole('button', { name: /turn on/i }))
    expect(await screen.findByRole('alert')).toHaveTextContent(/still off/i)
  })

  it('says how to undo a block', async () => {
    await openProfile(new FakeReminders({ status: 'blocked' }))
    expect(await screen.findByText(/notifications are blocked/i)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /turn on/i })).not.toBeInTheDocument()
  })

  it("when it can't be saved, it says so and keeps the old time", async () => {
    const reminders = new FakeReminders({ status: 'on', at: '19:00' })
    reminders.offline = true
    await openProfile(reminders)
    await userEvent.selectOptions(await time(), '7 AM')
    expect(await screen.findByRole('alert')).toHaveTextContent(/didn't save/i)
    expect(await time()).toHaveDisplayValue('7 PM')
  })

  it("isn't offered in a browser without push notifications", async () => {
    await openProfile(new FakeReminders({ status: 'unsupported' }))
    expect(screen.queryByText(/streak reminder/i)).not.toBeInTheDocument()
  })
  it("isn't offered to a guest: the server can't see their progress", async () => {
    await openProfile(new FakeReminders(), false)
    expect(screen.queryByText(/streak reminder/i)).not.toBeInTheDocument()
  })
})
