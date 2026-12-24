import { defineConfig, devices } from '@playwright/test'

const base = process.env.BASE_PATH ?? '/'

export default defineConfig({
  testDir: './e2e',
  testIgnore: '**/*.supabase.spec.ts', // these need a local Supabase: see playwright.supabase.config.ts
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? 'github' : 'list',
  use: { baseURL: `http://localhost:4173${base}`, trace: 'on-first-retry' },
  projects: [
    {
      name: 'android-phone',
      use: {
        ...devices['Pixel 7'],
        // Optional override for sandboxes with a preinstalled Chromium.
        launchOptions: process.env.PW_CHROMIUM_PATH ? { executablePath: process.env.PW_CHROMIUM_PATH } : {},
      },
    },
    // Safari's engine, for the parts that differ most: running Python and the editor. CI only: it needs `playwright install webkit`.
    ...(process.env.CI ? [{ name: 'iphone', testMatch: '**/lesson.spec.ts', use: { ...devices['iPhone 15'] } }] : []),
  ],
  webServer: {
    command: 'npm run build && npm run preview -- --port 4173 --strictPort',
    url: `http://localhost:4173${base}`,
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
  },
})
