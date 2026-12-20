/// <reference types="vitest/config" />
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import { VitePWA } from 'vite-plugin-pwa'
import { viteStaticCopy } from 'vite-plugin-static-copy'

// Served from https://<user>.github.io/python-for-packet-pushers/ in production.
const base = process.env.BASE_PATH ?? '/'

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
          dest: 'pyodide',
          rename: { stripBase: true },
        },
      ],
    }),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['favicon.svg', 'apple-touch-icon.png'],
      workbox: {
        globPatterns: ['**/*.{js,css,html,svg,png,json,woff2}'],
        globIgnores: ['pyodide/**'],
        // Python is ~13 MB: cache it on first use instead of at install, then it works offline.
        runtimeCaching: [
          {
            urlPattern: ({ url }) => url.pathname.includes('/pyodide/'),
            handler: 'CacheFirst',
            options: { cacheName: 'pyodide', expiration: { maxEntries: 20 } },
          },
        ],
      },
      manifest: {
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
    include: ['src/**/*.test.{ts,tsx}'],
    exclude: ['src/**/*.supabase.test.ts', 'node_modules/**'],
  },
})
