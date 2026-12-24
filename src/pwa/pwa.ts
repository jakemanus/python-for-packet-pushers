// The app as something installed on a device: adding it to the home screen, and moving to a new version.

export type PwaState = {
  /** The browser is ready to install the app (it isn't installed yet, and this browser can). */
  canInstall: boolean
  /** On an iPhone or iPad: open in a browser tab, or from the home screen. They have no install dialog, only Share. */
  iphone: 'browser' | 'installed' | null
  /** The learner said "Not now" to the offer on the home screen. */
  installDismissed: boolean
  /** A new version is downloaded and waiting. */
  updateReady: boolean
}

export interface Pwa {
  state(): PwaState
  subscribe(listener: (s: PwaState) => void): () => void
  /** Open the browser's own install dialog. */
  install(): Promise<void>
  dismissInstall(): void
  /** Restart the app in the new version. */
  update(): void
}
