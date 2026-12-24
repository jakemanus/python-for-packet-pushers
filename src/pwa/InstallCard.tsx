// Offers to put the app on the home screen, through the browser's own install dialog.
import './InstallCard.css'

type Props = {
  onInstall: () => void
  /** Leave out where the offer should stay put (the profile). */
  onDismiss?: () => void
}

export function InstallCard({ onInstall, onDismiss }: Props) {
  return (
    <section className="install" aria-label="Install the app">
      <p>Install the app to open it full screen from your home screen. It works with no signal too.</p>
      <div className="install__actions">
        <button type="button" className="secondary install__go" onClick={onInstall}>
          Install
        </button>
        {onDismiss && (
          <button type="button" className="secondary" onClick={onDismiss}>
            Not now
          </button>
        )}
      </div>
    </section>
  )
}
