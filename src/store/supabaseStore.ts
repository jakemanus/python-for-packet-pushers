// The account store: the same event log, kept in Supabase so phone and PC share it.
// Row-level security (supabase/migrations) limits every query to the signed-in user's rows.
import type { SupabaseClient } from '@supabase/supabase-js'
import type { ProgressEvent } from '../engine/engine'
import type { ProgressStore } from './store'

const PAGE = 1000 // PostgREST returns at most this many rows per request

export type AccountStore = ProgressStore & { appendMany(events: ProgressEvent[]): Promise<void> }

export function supabaseStore(client: SupabaseClient): AccountStore {
  const appendMany = async (events: ProgressEvent[]) => {
    for (let i = 0; i < events.length; i += PAGE) {
      const rows = events.slice(i, i + PAGE).map((e) => ({ id: e.id, at: e.at, body: e }))
      // an event already there (same id) is skipped, so syncing twice is safe
      const { error } = await client.from('events').upsert(rows, { onConflict: 'user_id,id', ignoreDuplicates: true })
      if (error) throw new Error(`Couldn't save progress to your account: ${error.message}`)
    }
  }
  return {
    append: (e) => appendMany([e]),
    appendMany,
    async all() {
      const out: ProgressEvent[] = []
      for (let from = 0; ; from += PAGE) {
        const { data, error } = await client.from('events').select('body').order('at').order('id').range(from, from + PAGE - 1)
        if (error) throw new Error(`Couldn't load progress from your account: ${error.message}`)
        out.push(...data.map((r) => r.body as ProgressEvent))
        if (data.length < PAGE) return out
      }
    },
  }
}
