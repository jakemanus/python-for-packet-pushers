/// <reference types="vitest/config" />
import react from '@vitejs/plugin-react'
import { readFileSync } from 'node:fs'
import { defineConfig } from 'vite'
import { VitePWA } from 'vite-plugin-pwa'
import { viteStaticCopy } from 'vite-plugin-static-copy'

// Served from https://<user>.github.io/python-for-packet-pushers/ in production.
const base = process.env.BASE_PATH ?? '/'
// Python's folder carries its version, so an update never mixes old and new files.
const pyodideVersion = (JSON.parse(readFileSync('node_modules/pyodide/package.json', 'utf8')) as { version: string }).version

export default defineConfig({
  base,
  optimizeDeps: { exclude: ['pyodide'] },
  worker: { format: 'es' },
  plugins: [
    react(),
    // Serve Python (Pyodide) from our own site so it works offline and needs no CDN.
    viteStaticCopy({
      targets: [
        {
          src: ['pyodide.asm.mjs', 'pyodide.asm.wasm', 'python_stdlib.zip', 'pyodide-lock.json', 'pyodide.mjs'].map(
            (f) => `node_modules/pyodide/${f}`,
          ),
          dest: `pyodide-${pyodideVersion}`,
          rename: { stripBase: true },
        },
      ],
    }),
    VitePWA({
      // A new version waits until the learner taps Update (or closes the app), so it can't break a lesson in progress.
      registerType: 'prompt',
      includeAssets: ['favicon.svg', 'apple-touch-icon.png'],
      workbox: {
        // Everything, Python (~13 MB) included, is saved on the first visit, so one visit is enough to work offline.
        globPatterns: ['**/*.{js,mjs,wasm,zip,css,html,svg,png,json,woff2}'],
        maximumFileSizeToCacheInBytes: 20 * 1024 * 1024,
        // These paths change when their content does, so the copy the page just downloaded can be reused.
        dontCacheBustURLsMatching: /^(assets|pyodide-[^/]+)\//,
        clientsClaim: true,
        importScripts: ['push-sw.js'], // streak reminders
      },
      manifest: {
        id: base, // permanent: it's how a phone knows an installed copy is this app
        name: 'Python for Packet Pushers',
        short_name: 'Packet Pushers',
        description: 'Learn Python through real network engineering tasks.',
        theme_color: '#0e1b2c',
        background_color: '#0e1b2c',
        display: 'standalone',
        orientation: 'portrait',
        start_url: '.',
        scope: '.',
        icons: [
          { src: 'pwa-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'pwa-512.png', sizes: '512x512', type: 'image/png' },
          { src: 'maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
    }),
  ],
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test-setup.ts'],
    include: ['src/**/*.test.{ts,tsx}', 'supabase/functions/**/*.test.ts'],
    exclude: ['src/**/*.supabase.test.ts', 'node_modules/**'],
  },
})
