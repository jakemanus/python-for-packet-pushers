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

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App account={createSupabaseAccount()} />
  </StrictMode>,
)
