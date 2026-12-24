// The real Account, backed by Supabase Auth. The publishable key is meant to ship in the app:
// row-level security, not the key, is what keeps each learner's rows private.
import { type Session, createClient } from '@supabase/supabase-js'
import { supabaseStore } from '../store/supabaseStore'
import { createBrowserReminders, supabaseReminders } from '../reminders/browserReminders'
import type { Account, AccountState } from './account'

const URL = import.meta.env.VITE_SUPABASE_URL ?? 'https://uancawjqyolhwozohgox.supabase.co'
const KEY = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY ?? 'sb_publishable_id6DIcexnuiD4lR6N5CIQA_eR8tPsuk'

/** Where sign-in comes back to: the app's own address (the Site URL set in Supabase). */
const back = () => new globalThis.URL(import.meta.env.BASE_URL, window.location.origin).href

export function createSupabaseAccount(): Account {
  // implicit flow: the emailed link works even when it's opened on another device than the one that asked
  const client = createClient(URL, KEY, { auth: { flowType: 'implicit', detectSessionInUrl: true, persistSession: true } })
  let session: Session | null = null
  const listeners = new Set<(s: AccountState) => void>()
  const state = (): AccountState => (session?.user ? { status: 'signed_in', email: session.user.email ?? '' } : { status: 'guest' })
  client.auth.onAuthStateChange((_event, s) => {
    const was = session?.user?.id
    session = s
    if (was !== s?.user?.id) for (const l of listeners) l(state())
  })
  const store = supabaseStore(client)
  const reminders = createBrowserReminders(supabaseReminders(client))
  return {
    state,
    subscribe(listener) {
      listeners.add(listener)
      return () => listeners.delete(listener)
    },
    async sendSignInLink(email) {
      const { error } = await client.auth.signInWithOtp({ email, options: { emailRedirectTo: back() } })
      if (error) throw new Error(error.message)
    },
    async signInWithCode(email, code) {
      const { error } = await client.auth.verifyOtp({ email, token: code, type: 'email' })
      if (error) throw new Error(error.message)
    },
    async googleAvailable() {
      // Supabase reports which providers are switched on; the button only shows once Google is set up
      const res = await fetch(`${URL}/auth/v1/settings`, { headers: { apikey: KEY } })
      if (!res.ok) return false
      const settings = (await res.json()) as { external?: { google?: boolean } }
      return settings.external?.google === true
    },
    async signInWithGoogle() {
      const { error } = await client.auth.signInWithOAuth({ provider: 'google', options: { redirectTo: back() } })
      if (error) throw new Error(error.message)
    },
    async signOut() {
      await reminders.turnOff() // while still signed in, so the server forgets this device
      await client.auth.signOut()
    },
    details() {
      const user = session?.user
      if (!user) return null
      const { full_name: name, avatar_url: picture } = user.user_metadata as { full_name?: string; avatar_url?: string } // from Google
      return { id: user.id, email: user.email ?? '', created_at: user.created_at, name, picture }
    },
    async deleteAccount() {
      const { error } = await client.rpc('delete_account')
      if (error) throw new Error(error.message)
      await reminders.turnOff()
      await client.auth.signOut({ scope: 'local' })
    },
    store: () => (session?.user ? store : null),
    reminders: () => (session?.user ? reminders : null),
  }
}
