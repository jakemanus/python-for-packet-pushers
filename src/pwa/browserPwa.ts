// The real Pwa. Create it before React renders: Chrome may offer the install only once, early in the page's life.
import type { Pwa, PwaState } from './pwa'

/** Chrome's install offer (not in TypeScript's DOM types). */
type InstallPromptEvent = Event & { prompt(): Promise<unknown> }

/** Start watching for new versions; returns how to switch to a waiting one (this restarts the page). */
export type WatchForUpdates = (onReady: () => void) => () => Promise<void>

/** iPhone and iPad. An iPad says it's a Mac, but Macs have no touch screen. */
function iphoneMode(): PwaState['iphone'] {
  const { userAgent, maxTouchPoints } = navigator
  if (!/iPhone|iPad|iPod/.test(userAgent) && !(userAgent.includes('Macintosh') && maxTouchPoints > 1)) return null
  return (navigator as { standalone?: boolean }).standalone ? 'installed' : 'browser' // Apple's own flag, not in TypeScript's DOM types
}

const DISMISSED = 'pfpp-install-dismissed'

export function createBrowserPwa(watchForUpdates: WatchForUpdates): Pwa {
  let offer: InstallPromptEvent | null = null
  let state: PwaState = {
    canInstall: false, iphone: iphoneMode(), installDismissed: localStorage.getItem(DISMISSED) !== null, updateReady: false,
  }
  // iPhones clear out sites they think are unused; this asks them not to (without a prompt, unlike Firefox)
  if (state.iphone) navigator.storage?.persist?.().catch(() => {})
  const listeners = new Set<(s: PwaState) => void>()
  const set = (s: Partial<PwaState>) => {
    state = { ...state, ...s }
    for (const l of listeners) l(state)
  }
  const setOffer = (e: InstallPromptEvent | null) => {
    offer = e
    set({ canInstall: e !== null })
  }

  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault() // our own button instead of Chrome's banner
    setOffer(e as InstallPromptEvent)
  })
  window.addEventListener('appinstalled', () => setOffer(null))
  const activate = watchForUpdates(() => set({ updateReady: true }))

  return {
    state: () => state,
    subscribe(listener) {
      listeners.add(listener)
      return () => {
        listeners.delete(listener)
      }
    },
    async install() {
      const e = offer
      if (!e) return
      setOffer(null) // an offer can be opened only once; Chrome sends another if they change their mind
      await e.prompt()
    },
    dismissInstall() {
      localStorage.setItem(DISMISSED, '1')
      set({ installDismissed: true })
    },
    update: () => void activate(),
  }
}
