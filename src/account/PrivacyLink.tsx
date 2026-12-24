// The privacy page is a plain HTML file (public/privacy.html), so it has its own address to give Google and opens without the app.
import './AccountPanel.css'

export const PrivacyLink = () => (
  <a className="privacy-link" href={`${import.meta.env.BASE_URL}privacy.html`}>
    Privacy: what we store and why
  </a>
)
