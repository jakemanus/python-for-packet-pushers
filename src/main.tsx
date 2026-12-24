import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource/atkinson-hyperlegible-next/latin-400.css'
import '@fontsource/atkinson-hyperlegible-next/latin-600.css'
import '@fontsource/atkinson-hyperlegible-next/latin-800.css'
import '@fontsource/atkinson-hyperlegible-mono/latin-400.css'
import '@fontsource/atkinson-hyperlegible-mono/latin-600.css'
import './index.css'
import App from './App.tsx'
import { createSupabaseAccount } from './account/supabaseAccount'
import { createBrowserPwa } from './pwa/browserPwa'
import { trackKeyboard } from './pwa/keyboard'
import { watchServiceWorker } from './pwa/serviceWorker'

trackKeyboard()
const pwa = createBrowserPwa(watchServiceWorker)
// Python used to be kept in its own cache; it's now saved with the rest of the app.
void globalThis.caches?.delete('pyodide')

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App account={createSupabaseAccount()} pwa={pwa} />
  </StrictMode>,
)
