// Tests that need a real Supabase: run `npx supabase start` first (CI does). See supabase/README.md.
import { defineConfig } from 'vitest/config'

export default defineConfig({
  test: { environment: 'node', include: ['src/**/*.supabase.test.ts'], testTimeout: 20_000 },
})
