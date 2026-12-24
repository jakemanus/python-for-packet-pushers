import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createBrowserPwa } from './browserPwa'

/** Chrome's "you may offer an install" event. */
function installEvent() {
  return Object.assign(new Event('beforeinstallprompt', { cancelable: true }), { prompt: vi.fn(async () => ({ outcome: 'accepted' })) })
}
const noUpdates = () => async () => {}

beforeEach(() => localStorage.clear())

describe('the browser side of installing', () => {
  it("holds Chrome's install offer and opens it when asked, once", async () => {
    const pwa = createBrowserPwa(noUpdates)
    const seen: boolean[] = []
    pwa.subscribe((s) => seen.push(s.canInstall))
    const e = installEvent()
    window.dispatchEvent(e)
    expect(e.defaultPrevented).toBe(true) // our button instead of Chrome's own banner
    expect(pwa.state().canInstall).toBe(true)
    await pwa.install()
    await pwa.install()
    expect(e.prompt).toHaveBeenCalledTimes(1)
    expect(seen).toEqual([true, false])
  })

  it('stops offering once the app is installed some other way', () => {
    const pwa = createBrowserPwa(noUpdates)
    window.dispatchEvent(installEvent())
    window.dispatchEvent(new Event('appinstalled'))
    expect(pwa.state().canInstall).toBe(false)
  })

  it('remembers "Not now" the next time the app opens', () => {
    createBrowserPwa(noUpdates).dismissInstall()
    expect(createBrowserPwa(noUpdates).state().installDismissed).toBe(true)
  })

  it('says when a new version is waiting and switches to it when asked', () => {
    const activate = vi.fn(async () => {})
    let ready = () => {}
    const pwa = createBrowserPwa((onReady) => {
      ready = onReady
      return activate
    })
    expect(pwa.state().updateReady).toBe(false)
    ready()
    expect(pwa.state().updateReady).toBe(true)
    pwa.update()
    expect(activate).toHaveBeenCalledTimes(1)
  })
})
