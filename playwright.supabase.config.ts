// The whole journey against a real local Supabase: run `npx supabase start` first (CI does). See supabase/README.md.
import { defineConfig } from '@playwright/test'
import base from './playwright.config.ts'

const need = (name: string): string => {
  const v = process.env[name]
  if (!v) throw new Error(`${name} is not set: start Supabase and export \`npx supabase status -o env\``)
  return v
}
// The local stack's site_url (supabase/config.jsonc): sign-in links only come back here.
const url = 'http://127.0.0.1:3000/'

export default defineConfig({
  ...base,
  testIgnore: [],
  testMatch: '**/*.supabase.spec.ts',
  projects: base.projects!.slice(0, 1), // the phone only: the iPhone project is for lesson.spec.ts
  use: { ...base.use, baseURL: url },
  webServer: {
    // a separate build, so it never mixes with the one that talks to the real project
    command:
      'npx vite build --outDir node_modules/.tmp/dist-supabase --emptyOutDir && npx vite preview --outDir node_modules/.tmp/dist-supabase --host 127.0.0.1 --port 3000 --strictPort',
    url,
    env: { BASE_PATH: '/', VITE_SUPABASE_URL: need('API_URL'), VITE_SUPABASE_PUBLISHABLE_KEY: need('PUBLISHABLE_KEY') },
    reuseExistingServer: false,
    timeout: 120_000,
  },
})
