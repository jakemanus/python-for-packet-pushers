// Registers the service worker that keeps the whole app, Python included, on the device.
import { registerSW } from 'virtual:pwa-register'
import type { WatchForUpdates } from './browserPwa'

export const watchServiceWorker: WatchForUpdates = (onReady) =>
  registerSW({
    onNeedRefresh: onReady,
    onRegisteredSW(_url, registration) {
      // An installed app can stay open for days, so look for a new version whenever it comes back to the front.
      document.addEventListener('visibilitychange', () => {
        if (document.visibilityState === 'visible') registration?.update().catch(() => {}) // offline: next time
      })
    },
  })
