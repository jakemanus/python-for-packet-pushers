// Web Push with nothing but Web Crypto: the message is encrypted so only the learner's browser can read
// it (RFC 8291, aes128gcm), and the request is signed so the push service knows it's us (VAPID, RFC 8292).

type Bytes = Uint8Array<ArrayBuffer>
export type PushKeys = { publicKey: string; privateKey: JsonWebKey }
export type PushTarget = { endpoint: string; p256dh: string; auth: string }

/** Push services want a way to look up the sender: the app's address. */
const CONTACT = 'https://jakemanus.github.io/python-for-packet-pushers/'
const KEEP_FOR = 3 * 60 * 60 // seconds a push service holds a reminder for a phone that's off
const RECORD_SIZE = 4096
const P256 = { namedCurve: 'P-256' }

const utf8 = (s: string): Bytes => new TextEncoder().encode(s)
const concat = (...parts: Uint8Array[]): Bytes => new Uint8Array(parts.flatMap((p) => [...p]))

export function toBase64Url(bytes: Uint8Array): string {
  return btoa(String.fromCharCode(...bytes)).replaceAll('+', '-').replaceAll('/', '_').replaceAll('=', '')
}
export function fromBase64Url(text: string): Bytes {
  return Uint8Array.from(atob(text.replaceAll('-', '+').replaceAll('_', '/')), (c) => c.charCodeAt(0))
}

/** A key as the 65 raw bytes browsers and push services use. */
const rawPublicKey = (jwk: JsonWebKey) => concat(new Uint8Array([4]), fromBase64Url(jwk.x!), fromBase64Url(jwk.y!))

/** The app's own signing keys. Browsers tie a subscription to the public one, so these must never change. */
export async function newKeys(): Promise<PushKeys> {
  const pair = await crypto.subtle.generateKey({ name: 'ECDSA', ...P256 }, true, ['sign', 'verify'])
  const { kty, crv, x, y, d } = await crypto.subtle.exportKey('jwk', pair.privateKey)
  return { publicKey: toBase64Url(rawPublicKey({ x, y })), privateKey: { kty, crv, x, y, d } }
}

async function hkdf(salt: Bytes, secret: Bytes, info: Bytes, length: number): Promise<Bytes> {
  const key = await crypto.subtle.importKey('raw', secret, 'HKDF', false, ['deriveBits'])
  return new Uint8Array(await crypto.subtle.deriveBits({ name: 'HKDF', hash: 'SHA-256', salt, info }, key, length * 8))
}

async function oneTimeSender(): Promise<JsonWebKey> {
  const pair = await crypto.subtle.generateKey({ name: 'ECDH', ...P256 }, true, ['deriveBits'])
  return crypto.subtle.exportKey('jwk', pair.privateKey)
}

/** `fixed` is only for checking against the RFC's worked example: a real message needs a new sender and salt. */
export async function encrypt(
  text: string, to: { p256dh: string; auth: string }, fixed?: { sender: JsonWebKey; salt: Bytes },
): Promise<Bytes> {
  const sender = fixed?.sender ?? (await oneTimeSender())
  const salt = fixed?.salt ?? crypto.getRandomValues(new Uint8Array(16))
  const receiverPublic = fromBase64Url(to.p256dh)
  const senderPublic = rawPublicKey(sender)

  const { kty, crv, x, y, d } = sender
  const senderKey = await crypto.subtle.importKey('jwk', { kty, crv, x, y, d }, { name: 'ECDH', ...P256 }, false, ['deriveBits'])
  const receiverKey = await crypto.subtle.importKey('raw', receiverPublic, { name: 'ECDH', ...P256 }, false, [])
  const shared = new Uint8Array(await crypto.subtle.deriveBits({ name: 'ECDH', public: receiverKey }, senderKey, 256))

  const secret = await hkdf(fromBase64Url(to.auth), shared, concat(utf8('WebPush: info\0'), receiverPublic, senderPublic), 32)
  const contentKey = await hkdf(salt, secret, utf8('Content-Encoding: aes128gcm\0'), 16)
  const nonce = await hkdf(salt, secret, utf8('Content-Encoding: nonce\0'), 12)

  const aes = await crypto.subtle.importKey('raw', contentKey, 'AES-GCM', false, ['encrypt'])
  const lastRecord = 2 // marks the end of the message
  const sealed = await crypto.subtle.encrypt({ name: 'AES-GCM', iv: nonce }, aes, new Uint8Array([...utf8(text), lastRecord]))

  const recordSize = new Uint8Array(4)
  new DataView(recordSize.buffer).setUint32(0, RECORD_SIZE)
  return concat(salt, recordSize, new Uint8Array([senderPublic.length]), senderPublic, new Uint8Array(sealed))
}

async function signature(audience: string, keys: PushKeys, now: Date): Promise<string> {
  const part = (o: object) => toBase64Url(utf8(JSON.stringify(o)))
  const exp = Math.floor(now.getTime() / 1000) + 12 * 60 * 60
  const unsigned = `${part({ typ: 'JWT', alg: 'ES256' })}.${part({ aud: audience, exp, sub: CONTACT })}`
  const key = await crypto.subtle.importKey('jwk', keys.privateKey, { name: 'ECDSA', ...P256 }, false, ['sign'])
  const signed = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, utf8(unsigned))
  return `${unsigned}.${toBase64Url(new Uint8Array(signed))}`
}

export async function pushRequest(to: PushTarget, text: string, keys: PushKeys, now: Date): Promise<Request> {
  return new Request(to.endpoint, {
    method: 'POST',
    redirect: 'manual',
    headers: {
      Authorization: `vapid t=${await signature(new URL(to.endpoint).origin, keys, now)}, k=${keys.publicKey}`,
      'Content-Encoding': 'aes128gcm',
      'Content-Type': 'application/octet-stream',
      TTL: String(KEEP_FOR),
      Urgency: 'high', // it's for a time of day the learner picked, so it shouldn't wait for the phone to wake up
      Topic: 'streak', // an undelivered reminder is replaced by the next, never stacked
    },
    body: await encrypt(text, to),
  })
}
