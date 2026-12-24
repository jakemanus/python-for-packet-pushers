// Called by the database every 15 minutes when a reminder is due (public.send_due_reminders).
import { type DueReminder, type ReminderDb, sendDue } from './sendDue.ts'
import type { PushKeys } from './webpush.ts'

declare const Deno: { env: { get(name: string): string | undefined }; serve(handler: (req: Request) => Promise<Response>): void }

const env = (name: string) => Deno.env.get(name) ?? ''
// Supabase gives its functions these. The service role key is the older kind, which projects can switch off.
const secretKey = (JSON.parse(env('SUPABASE_SECRET_KEYS') || '{}') as { default?: string }).default ?? env('SUPABASE_SERVICE_ROLE_KEY')

async function rest<T>(path: string, method: 'POST' | 'DELETE', body?: object): Promise<T> {
  const res = await fetch(`${env('SUPABASE_URL')}/rest/v1/${path}`, {
    method,
    headers: {
      apikey: secretKey,
      'content-type': 'application/json',
      // the older key is a sign-in token as well, and has to be sent as one
      ...(secretKey.startsWith('sb_') ? {} : { authorization: `Bearer ${secretKey}` }),
    },
    body: body && JSON.stringify(body),
  })
  if (!res.ok) throw new Error(`${method} ${path} answered ${res.status}: ${await res.text()}`)
  const text = await res.text()
  return (text ? JSON.parse(text) : undefined) as T
}
const rpc = <T>(name: string, args: object = {}) => rest<T>(`rpc/${name}`, 'POST', args)

const db: ReminderDb = {
  async keys() {
    const [row] = await rpc<{ public_key: string; private_key: JsonWebKey }[]>('reminder_keys')
    return row ? { publicKey: row.public_key, privateKey: row.private_key } : null
  },
  async saveKeys(keys) {
    await rpc('save_reminder_keys', { public_key: keys.publicKey, private_key: keys.privateKey })
    return (await db.keys()) as PushKeys // whichever were stored first
  },
  due: () => rpc<DueReminder[]>('due_reminders'),
  markReminded: (id) => rpc('mark_reminded', { reminder_id: id }),
  remove: (id) => rest(`reminders?id=eq.${id}`, 'DELETE'),
}

Deno.serve(async (req) => {
  const secret = req.headers.get('x-reminder-secret')
  if (!secret || !(await rpc<boolean>('is_reminder_secret', { secret }))) return new Response('not allowed', { status: 401 })
  const count = await sendDue(db, (r) => fetch(r, { signal: AbortSignal.timeout(10_000) }), new Date())
  console.log('reminders', JSON.stringify(count))
  return Response.json(count)
})
