// A stand-in Account for tests: no network, sign-in happens when the test says so.
import type { ProgressEvent } from '../engine/engine'
import { MemoryStore } from '../store/store'
import type { AccountStore } from '../store/supabaseStore'
import type { Reminders } from '../reminders/reminders'
import type { Account, AccountState } from './account'

export class FakeAccount implements Account {
  current: AccountState = { status: 'guest' }
  linksSent: string[] = []
  offline = false
  google = false
  googleStarted = 0
  deleted = false
  remindersHere: Reminders | null = null
  cloud = new MemoryStore()
  private listeners = new Set<(s: AccountState) => void>()
  private cloudStore: AccountStore = {
    append: async (e) => this.appendMany([e]),
    appendMany: async (events) => this.appendMany(events),
    all: async () => {
      if (this.offline) throw new Error('offline')
      return this.cloud.all()
    },
  }
  private async appendMany(events: ProgressEvent[]) {
    if (this.offline) throw new Error('offline')
    for (const e of events) await this.cloud.append(e)
  }
  state = () => this.current
  subscribe(l: (s: AccountState) => void) {
    this.listeners.add(l)
    return () => {
      this.listeners.delete(l)
    }
  }
  async sendSignInLink(email: string) {
    this.linksSent.push(email)
  }
  /** The emailed code is 123456. */
  async signInWithCode(email: string, code: string) {
    if (code !== '123456') throw new Error('Token has expired or is invalid')
    this.signIn(email)
  }
  async googleAvailable() {
    return this.google
  }
  async signInWithGoogle() {
    this.googleStarted++
  }
  async signOut() {
    this.set({ status: 'guest' })
  }
  details = () =>
    this.current.status === 'signed_in' ? { id: 'user-1', email: this.current.email, created_at: '2026-12-01T00:00:00Z' } : null
  async deleteAccount() {
    if (this.offline) throw new Error('offline')
    this.deleted = true
    this.cloud = new MemoryStore()
    this.set({ status: 'guest' })
  }
  store = () => (this.current.status === 'signed_in' ? this.cloudStore : null)
  reminders = () => (this.current.status === 'signed_in' ? this.remindersHere : null)
  /** The learner opened the emailed link. */
  signIn(email: string) {
    this.set({ status: 'signed_in', email })
  }
  private set(s: AccountState) {
    this.current = s
    for (const l of this.listeners) l(s)
  }
}
