// The real Account, backed by Supabase Auth. The publishable key is meant to ship in the app:
// row-level security, not the key, is what keeps each learner's rows private.
import { type Session, createClient } from '@supabase/supabase-js'
import { supabaseStore } from '../store/supabaseStore'
import type { Account, AccountState } from './account'

const URL = import.meta.env.VITE_SUPABASE_URL ?? 'https://uancawjqyolhwozohgox.supabase.co'
const KEY = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY ?? 'sb_publishable_id6DIcexnuiD4lR6N5CIQA_eR8tPsuk'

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
  return {
    state,
    subscribe(listener) {
      listeners.add(listener)
      return () => listeners.delete(listener)
    },
    async sendSignInLink(email) {
      const back = new globalThis.URL(import.meta.env.BASE_URL, window.location.origin).href
      const { error } = await client.auth.signInWithOtp({ email, options: { emailRedirectTo: back } })
      if (error) throw new Error(error.message)
    },
    async signOut() {
      await client.auth.signOut()
    },
    store: () => (session?.user ? store : null),
  }
}
