// A stand-in Pwa for tests: the test decides when the browser offers an install or an update.
import type { Pwa, PwaState } from './pwa'

export class FakePwa implements Pwa {
  installs = 0
  updates = 0
  private current: PwaState
  private listeners = new Set<(s: PwaState) => void>()
  constructor(state: Partial<PwaState> = {}) {
    this.current = { canInstall: false, iphone: null, installDismissed: false, updateReady: false, ...state }
  }
  state = () => this.current
  subscribe(l: (s: PwaState) => void) {
    this.listeners.add(l)
    return () => {
      this.listeners.delete(l)
    }
  }
  async install() {
    this.installs++
    this.set({ canInstall: false })
  }
  dismissInstall() {
    this.set({ installDismissed: true })
  }
  update() {
    this.updates++
  }
  set(s: Partial<PwaState>) {
    this.current = { ...this.current, ...s }
    for (const l of this.listeners) l(this.current)
  }
}
