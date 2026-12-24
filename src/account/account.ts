// Who the learner is: a guest (progress on this device only) or signed in (progress synced to Supabase).
import type { Reminders } from '../reminders/reminders'
import type { AccountStore } from '../store/supabaseStore'

export type AccountState = { status: 'guest' } | { status: 'signed_in'; email: string }

/** What the account itself holds about the learner, for their data export. */
export type AccountDetails = { id: string; email: string; created_at: string; name?: string; picture?: string }

export interface Account {
  state(): AccountState
  /** Called whenever the state changes (sign-in from an emailed link, sign-out). Returns an unsubscribe. */
  subscribe(listener: (s: AccountState) => void): () => void
  /** Email a one-time sign-in link: no passwords. */
  sendSignInLink(email: string): Promise<void>
  /** Sign in with the code from that email, where the link would open the wrong app. Throws if it's wrong or expired. */
  signInWithCode(email: string, code: string): Promise<void>
  /** Whether Google sign-in is switched on for this project. */
  googleAvailable(): Promise<boolean>
  /** Leave for Google's sign-in page; it comes back to the app signed in. */
  signInWithGoogle(): Promise<void>
  signOut(): Promise<void>
  /** null for a guest. */
  details(): AccountDetails | null
  /** Remove the account and everything stored for it on the server, then sign out. Throws if nothing was removed. */
  deleteAccount(): Promise<void>
  /** The signed-in learner's event log in the cloud, or null for a guest. */
  store(): AccountStore | null
  /** Streak reminders on this device, or null for a guest: the server works them out from the synced log. */
  reminders(): Reminders | null
}
