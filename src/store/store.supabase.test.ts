// The Supabase store against a local Supabase stack (npx supabase start): the same contract as the
// on-device store, plus row-level security: one user can never read or write another's events.
import { createClient } from '@supabase/supabase-js'
import { beforeAll, describe, expect, it } from 'vitest'
import type { ProgressEvent } from '../engine/engine'
import { progressStoreContract } from './contract'
import { supabaseStore } from './supabaseStore'

// From the running local stack: `npx supabase status -o env` (CI exports these). Never real project keys.
const need = (name: string): string => {
  const v = import.meta.env[name]
  if (!v) throw new Error(`${name} is not set: start Supabase and export \`npx supabase status -o env\``)
  return v
}
const URL = need('API_URL')
const PUBLISHABLE = need('PUBLISHABLE_KEY')
const SECRET = need('SECRET_KEY')
const options = { auth: { persistSession: false, autoRefreshToken: false } }

const admin = createClient(URL, SECRET, options)
let n = 0

/** A brand-new signed-in user, and a client acting as them. */
async function newUser() {
  const email = `learner${Date.now()}-${n++}@example.com`
  const password = 'test-password-123'
  const { data, error } = await admin.auth.admin.createUser({ email, password, email_confirm: true })
  if (error) throw error
  const client = createClient(URL, PUBLISHABLE, options)
  const signIn = await client.auth.signInWithPassword({ email, password })
  if (signIn.error) throw signIn.error
  return { id: data.user.id, client }
}

const ev = (id: string): ProgressEvent => ({ id, type: 'lesson_completed', at: '2026-12-20T15:00:00Z', lessonId: 'acc-l01' })

progressStoreContract('Supabase store', async () => supabaseStore((await newUser()).client))

describe('Supabase row-level security', () => {
  let alice: Awaited<ReturnType<typeof newUser>>
  let bob: Awaited<ReturnType<typeof newUser>>
  beforeAll(async () => {
    alice = await newUser()
    bob = await newUser()
    await supabaseStore(alice.client).append(ev('alice-1'))
  })

  it("one user cannot read another's events", async () => {
    expect(await supabaseStore(bob.client).all()).toEqual([])
    const { data } = await bob.client.from('events').select('id').eq('user_id', alice.id)
    expect(data).toEqual([])
  })

  it("one user cannot write into another's log", async () => {
    const { error } = await bob.client.from('events').insert({ user_id: alice.id, id: 'forged', at: '2026-12-20T15:00:00Z', body: ev('forged') })
    expect(error).not.toBeNull()
    expect((await supabaseStore(alice.client).all()).map((e) => e.id)).toEqual(['alice-1'])
  })

  it('events cannot be changed or deleted once written', async () => {
    await alice.client.from('events').update({ body: ev('changed') }).eq('id', 'alice-1')
    await alice.client.from('events').delete().eq('id', 'alice-1')
    expect((await supabaseStore(alice.client).all()).map((e) => e.id)).toEqual(['alice-1'])
  })

  it('a signed-out visitor sees nothing', async () => {
    const anon = createClient(URL, PUBLISHABLE, options)
    const { data } = await anon.from('events').select('id')
    expect(data ?? []).toEqual([])
  })

  it('a signed-out visitor can only call keep_alive (the scheduled ping)', async () => {
    const anon = createClient(URL, PUBLISHABLE, options)
    const { data, error } = await anon.rpc('keep_alive')
    expect(error).toBeNull()
    expect(typeof data).toBe('string')
    const insert = await anon.from('events').insert({ id: 'x', at: '2026-12-20T15:00:00Z', body: ev('x') })
    expect(insert.error).not.toBeNull()
  })

  it('every new account gets a profile', async () => {
    const { data } = await alice.client.from('profiles').select('id')
    expect(data).toEqual([{ id: alice.id }])
  })
})

describe('Deleting an account', () => {
  const rowsFor = async (table: string, column: string, id: string) => (await admin.from(table).select(column).eq(column, id)).data

  it("removes the caller's sign-in, profile and events, and nobody else's", async () => {
    const [alice, bob] = [await newUser(), await newUser()]
    await supabaseStore(alice.client).append(ev('alice-1'))
    await supabaseStore(bob.client).append(ev('bob-1'))

    const { error } = await alice.client.rpc('delete_account')

    expect(error).toBeNull()
    expect((await admin.auth.admin.getUserById(alice.id)).data.user).toBeNull()
    expect(await rowsFor('events', 'user_id', alice.id)).toEqual([])
    expect(await rowsFor('profiles', 'id', alice.id)).toEqual([])
    expect((await admin.auth.admin.getUserById(bob.id)).data.user?.id).toBe(bob.id)
    expect((await supabaseStore(bob.client).all()).map((e) => e.id)).toEqual(['bob-1'])
  })

  it('another device still holding the old sign-in cannot put progress back', async () => {
    const alice = await newUser()
    expect((await alice.client.rpc('delete_account')).error).toBeNull()
    await expect(supabaseStore(alice.client).append(ev('late'))).rejects.toThrow()
    expect(await rowsFor('events', 'user_id', alice.id)).toEqual([])
  })

  it('a signed-out visitor cannot call it', async () => {
    const { error } = await createClient(URL, PUBLISHABLE, options).rpc('delete_account')
    expect(error?.code).toBe('42501') // permission denied, not "no such function"
  })
})
