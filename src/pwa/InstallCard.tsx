// Offers to put the app on the home screen: through the browser's own install dialog, or by hand on an iPhone.
import './InstallCard.css'

type Props = {
  /** Opens the browser's install dialog. */
  onInstall?: () => void
  /** On an iPhone there's no dialog to open, so show the steps. Says who's signed in, or null without accounts. */
  iphone?: { account: 'guest' | 'signed_in' | null }
  /** Leave out where the offer should stay put (the profile). */
  onDismiss?: () => void
}

export function InstallCard({ onInstall, iphone, onDismiss }: Props) {
  return (
    <section className="install" aria-label="Install the app">
      <p>Install the app to open it full screen from your home screen. It works with no signal too.</p>
      {iphone && (
        <>
          <p>
            Tap <strong>Share</strong> (in Safari it may be under the ••• button), then <strong>Add to Home Screen</strong>.
          </p>
          {iphone.account === 'guest' && (
            <p>
              Sign in on your profile first, then again in the installed app. It keeps its own progress, separate from this browser, so signing in
              is what carries yours over.
            </p>
          )}
          {iphone.account === 'signed_in' && <p>Sign in again in the installed app, and your progress will be there.</p>}
        </>
      )}
      {(onInstall || onDismiss) && (
        <div className="install__actions">
          {onInstall && (
            <button type="button" className="secondary install__go" onClick={onInstall}>
              Install
            </button>
          )}
          {onDismiss && (
            <button type="button" className="secondary" onClick={onDismiss}>
              Not now
            </button>
          )}
        </div>
      )}
    </section>
  )
}
