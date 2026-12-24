// Stand-in Reminders for tests: no browser prompt, no server.
import type { ReminderState, Reminders } from './reminders'

export class FakeReminders implements Reminders {
  current: ReminderState
  /** How the learner answers the browser's permission question. */
  answer: 'allow' | 'close' | 'block' = 'allow'
  offline = false
  constructor(current: ReminderState = { status: 'off' }) {
    this.current = current
  }
  state = async () => this.current
  async turnOn(at: string) {
    if (this.offline) throw new Error('offline')
    if (this.answer === 'allow') this.current = { status: 'on', at }
    if (this.answer === 'block') this.current = { status: 'blocked' }
    return this.current
  }
  async turnOff() {
    this.current = { status: 'off' }
    return this.current
  }
  saved = async () => (this.current.status === 'on' ? [{ at: this.current.at, time_zone: 'America/Chicago' }] : [])
}
