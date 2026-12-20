// Who the learner is: a guest (progress on this device only) or signed in (progress synced to Supabase).
import type { AccountStore } from '../store/supabaseStore'

export type AccountState = { status: 'guest' } | { status: 'signed_in'; email: string }

export interface Account {
  state(): AccountState
  /** Called whenever the state changes (sign-in from an emailed link, sign-out). Returns an unsubscribe. */
  subscribe(listener: (s: AccountState) => void): () => void
  /** Email a one-time sign-in link: no passwords. */
  sendSignInLink(email: string): Promise<void>
  /** Whether Google sign-in is switched on for this project. */
  googleAvailable(): Promise<boolean>
  /** Leave for Google's sign-in page; it comes back to the app signed in. */
  signInWithGoogle(): Promise<void>
  signOut(): Promise<void>
  /** The signed-in learner's event log in the cloud, or null for a guest. */
  store(): AccountStore | null
}
