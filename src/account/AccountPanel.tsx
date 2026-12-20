// The account section of the profile: a guest asks for an emailed sign-in link; a signed-in learner sees who they are.
import { useState } from 'react'
import type { AccountState } from './account'
import './AccountPanel.css'

type Props = { state: AccountState; onSendLink: (email: string) => Promise<void>; onSignOut: () => void }

export function AccountPanel({ state, onSendLink, onSignOut }: Props) {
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
      setError(`The link didn't send. Check the address and try again. (${err instanceof Error ? err.message : String(err)})`)
    } finally {
      setSending(false)
    }
  }

  return (
    <section className="account" aria-labelledby="account-heading">
      <h2 id="account-heading">Save your progress</h2>
      <p>Your progress is on this device only. Sign in to keep it safe and pick it up on your computer too.</p>
      {sentTo ? (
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
            Email me a sign-in link
          </button>
          {error && <p role="alert" className="account__error">{error}</p>}
        </form>
      )}
    </section>
  )
}
