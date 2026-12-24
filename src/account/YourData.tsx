// The learner's control over their data: export it, delete the account, read the privacy page.
import { useState } from 'react'
import { PrivacyLink } from './PrivacyLink'

type Props = {
  /** Saves the file. `complete` is false when the account couldn't be reached for progress from other devices. */
  onExport: () => Promise<{ complete: boolean }>
  /** null when nobody is signed in: there is no account to delete. */
  onDelete: (() => Promise<void>) | null
}

export function YourData({ onExport, onDelete }: Props) {
  const [busy, setBusy] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [done, setDone] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  const attempt = async (work: () => Promise<string>, failed: string) => {
    setBusy(true)
    setDone(null)
    setError(null)
    try {
      setDone(await work())
    } catch (e) {
      setError(`${failed} (${e instanceof Error ? e.message : String(e)})`)
    } finally {
      setBusy(false)
    }
  }
  const exportData = () =>
    attempt(async () => {
      const { complete } = await onExport()
      return complete
        ? 'Exported. Look in your downloads.'
        : "Exported, but your account couldn't be reached, so the file has only the progress on this device."
    }, "The export didn't work. Try again.")
  const deleteAccount = (remove: () => Promise<void>) =>
    attempt(async () => {
      await remove()
      setConfirming(false)
      return 'Your account is deleted. The progress on this device is still here.'
    }, "Your account wasn't deleted. Check your connection and try again.")

  return (
    <section className="account" aria-labelledby="your-data-heading">
      <h2 id="your-data-heading">Your data</h2>
      <p>Export everything the app knows about you as a JSON file.</p>
      <button type="button" className="secondary" onClick={exportData} disabled={busy}>
        Export my data
      </button>
      {onDelete && !confirming && (
        <button type="button" className="secondary" onClick={() => setConfirming(true)} disabled={busy}>
          Delete my account
        </button>
      )}
      {onDelete && confirming && (
        <div className="account__confirm" role="group" aria-labelledby="delete-heading">
          <h3 id="delete-heading">Delete your account?</h3>
          <p>
            Your sign-in and all the progress saved to your account are removed from our database. This can't be undone. Progress on your
            own devices stays on them.
          </p>
          <div className="account__choices">
            <button type="button" className="secondary" onClick={() => setConfirming(false)} disabled={busy}>
              Keep my account
            </button>
            <button type="button" className="secondary account__delete" onClick={() => deleteAccount(onDelete)} disabled={busy}>
              Delete for good
            </button>
          </div>
        </div>
      )}
      {done && <p role="status" className="account__sent">{done}</p>}
      {error && <p role="alert" className="account__error">{error}</p>}
      <PrivacyLink />
    </section>
  )
}
