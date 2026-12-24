import { describe, expect, it } from 'vitest'
import { encrypt, fromBase64Url, newKeys, pushRequest, toBase64Url } from './webpush.ts'

// The worked example in RFC 8291, section 5 and appendix A.
const rfc = {
  text: 'When I grow up, I want to be a watermelon',
  p256dh: 'BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4',
  auth: 'BTBZMqHH6r4Tts7J_aSIgg',
  senderPublic: 'BP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A8',
  senderPrivate: 'yfWPiYE-n46HLnH0KqZOF1fJJU3MYrct3AELtAQ-oRw',
  salt: 'DGv6ra1nlYgDCS1FRnbzlw',
  body: 'DGv6ra1nlYgDCS1FRnbzlwAAEABBBP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A_yl95bQpu6cVPTpK4Mqgkf1CXztLVBSt2Ks3oZwbuwXPXLWyouBWLVWGNWQexSgSxsj_Qulcy4a-fN',
}

describe('web push', () => {
  it('encrypts exactly as the RFC 8291 example does', async () => {
    const [x, y] = [fromBase64Url(rfc.senderPublic).slice(1, 33), fromBase64Url(rfc.senderPublic).slice(33)]
    const jwk = { kty: 'EC', crv: 'P-256', x: toBase64Url(x), y: toBase64Url(y), d: rfc.senderPrivate }
    const body = await encrypt(rfc.text, rfc, { sender: jwk, salt: fromBase64Url(rfc.salt) })
    expect(toBase64Url(body)).toBe(rfc.body)
  })

  it('signs the request with our own key, for that push service only', async () => {
    const keys = await newKeys()
    const now = new Date('2026-12-24T19:00:00Z')
    const req = await pushRequest({ endpoint: 'https://fcm.googleapis.com/fcm/send/abc', p256dh: rfc.p256dh, auth: rfc.auth }, '{}', keys, now)

    expect(req.url).toBe('https://fcm.googleapis.com/fcm/send/abc')
    const [, token, key] = /^vapid t=([^,]+), k=(.+)$/.exec(req.headers.get('authorization')!)!
    expect(key).toBe(keys.publicKey)
    const [head, claims, signature] = token.split('.')
    expect(JSON.parse(new TextDecoder().decode(fromBase64Url(claims)))).toMatchObject({
      aud: 'https://fcm.googleapis.com', exp: now.getTime() / 1000 + 12 * 60 * 60,
    })
    const verifyKey = await crypto.subtle.importKey('raw', fromBase64Url(keys.publicKey), { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify'])
    const signed = new TextEncoder().encode(`${head}.${claims}`)
    expect(await crypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, verifyKey, fromBase64Url(signature), signed)).toBe(true)
  })
})
