// The account section of the profile: a guest asks for an emailed sign-in link; a signed-in learner sees who they are.
import { useEffect, useState } from 'react'
import type { AccountState } from './account'
import './AccountPanel.css'

type Props = {
  state: AccountState
  onSendLink: (email: string) => Promise<void>
  /** Set in the installed iPhone app: emailed links open Safari there, so the learner types the code instead. */
  onCode?: (email: string, code: string) => Promise<void>
  onSignOut: () => void
  googleAvailable: () => Promise<boolean>
  onGoogle: () => Promise<void>
}

// Google's "G", per their sign-in branding guidelines.
const GoogleG = () => (
  <svg viewBox="0 0 48 48" width="20" height="20" aria-hidden="true">
    <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z" />
    <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z" />
    <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z" />
    <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z" />
  </svg>
)

export function AccountPanel({ state, onSendLink, onCode, onSignOut, googleAvailable, onGoogle }: Props) {
  const [google, setGoogle] = useState(false)
  useEffect(() => {
    let live = true
    googleAvailable().then((on) => live && setGoogle(on), () => {})
    return () => {
      live = false
    }
  }, [googleAvailable])
  const [email, setEmail] = useState('')
  const [sentTo, setSentTo] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [sending, setSending] = useState(false)

  if (state.status === 'signed_in') {
    return (
      <section className="account" aria-labelledby="account-heading">
        <h2 id="account-heading">Account</h2>
        <p>Signed in as {state.email}. Your progress syncs between your phone and your computer.</p>
        <button type="button" className="secondary" onClick={onSignOut}>
          Sign out
        </button>
      </section>
    )
  }

  const send = async (e: React.FormEvent) => {
    e.preventDefault()
    setSending(true)
    setError(null)
    try {
      await onSendLink(email.trim())
      setSentTo(email.trim())
    } catch (err) {
      setError(`The ${onCode ? 'code' : 'link'} didn't send. Check the address and try again. (${err instanceof Error ? err.message : String(err)})`)
    } finally {
      setSending(false)
    }
  }

  return (
    <section className="account" aria-labelledby="account-heading">
      <h2 id="account-heading">Save your progress</h2>
      <p>Your progress is on this device only. Sign in to keep it safe and pick it up on your computer too.</p>
      {google && !sentTo && (
        <>
          <button
            type="button"
            className="account__google"
            onClick={() => onGoogle().catch((err: unknown) => setError(`Google sign-in didn't start. (${err instanceof Error ? err.message : String(err)})`))}
          >
            <GoogleG />
            Continue with Google
          </button>
          <p className="account__or">or get a {onCode ? 'code' : 'link'} by email</p>
        </>
      )}
      {sentTo && onCode ? (
        <CodeForm email={sentTo} onCode={onCode} />
      ) : sentTo ? (
        <p role="status" className="account__sent">
          Check your email at {sentTo} and open the link. Everything you've done here comes with you.
        </p>
      ) : (
        <form className="account__form" onSubmit={send}>
          <label htmlFor="account-email">Email</label>
          <input
            id="account-email"
            type="email"
            inputMode="email"
            autoComplete="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
          <button type="submit" className="primary" disabled={sending || !email.trim()}>
            Email me a sign-in {onCode ? 'code' : 'link'}
          </button>
          {error && <p role="alert" className="account__error">{error}</p>}
        </form>
      )}
    </section>
  )
}

function CodeForm({ email, onCode }: { email: string; onCode: (email: string, code: string) => Promise<void> }) {
  const [code, setCode] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [checking, setChecking] = useState(false)
  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setChecking(true)
    setError(null)
    try {
      await onCode(email, code.replace(/\s/g, ''))
    } catch (err) {
      setError(`That code didn't work. Check it, or go back and send a new one. (${err instanceof Error ? err.message : String(err)})`)
    } finally {
      setChecking(false)
    }
  }
  return (
    <form className="account__form" onSubmit={submit}>
      <p role="status" className="account__sent">
        Check your email at {email} and type the code here. Everything you've done here comes with you.
      </p>
      <label htmlFor="account-code">Code from the email</label>
      <input
        id="account-code" inputMode="numeric" autoComplete="one-time-code" required value={code} onChange={(e) => setCode(e.target.value)}
      />
      <button type="submit" className="primary" disabled={checking || !code.trim()}>
        Sign in
      </button>
      {error && <p role="alert" className="account__error">{error}</p>}
    </form>
  )
}
