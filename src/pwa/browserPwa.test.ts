import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createBrowserPwa } from './browserPwa'

/** Chrome's "you may offer an install" event. */
function installEvent() {
  return Object.assign(new Event('beforeinstallprompt', { cancelable: true }), { prompt: vi.fn(async () => ({ outcome: 'accepted' })) })
}
const noUpdates = () => async () => {}

beforeEach(() => localStorage.clear())
afterEach(() => vi.unstubAllGlobals())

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

describe('on an iPhone, where no browser offers an install', () => {
  const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1'
  const MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Safari/605.1.15'
  const iphoneOn = (navigator: object) => {
    vi.stubGlobal('navigator', navigator)
    return createBrowserPwa(noUpdates).state().iphone
  }

  it('tells a browser tab from the app on the home screen', () => {
    expect(iphoneOn({ userAgent: IPHONE, maxTouchPoints: 5, standalone: false })).toBe('browser')
    expect(iphoneOn({ userAgent: IPHONE, maxTouchPoints: 5, standalone: true })).toBe('installed')
  })

  it('knows an iPad, which says it is a Mac, from a real Mac', () => {
    expect(iphoneOn({ userAgent: MAC, maxTouchPoints: 5, standalone: false })).toBe('browser')
    expect(iphoneOn({ userAgent: MAC, maxTouchPoints: 0 })).toBe(null)
  })

  it('is not set anywhere else', () => {
    expect(iphoneOn({ userAgent: 'Mozilla/5.0 (Linux; Android 16; Pixel 7) Chrome/143.0 Mobile Safari/537.36', maxTouchPoints: 5 })).toBe(null)
  })

  it('asks the phone to keep the learner\'s progress', () => {
    const persist = vi.fn(async () => true)
    iphoneOn({ userAgent: IPHONE, maxTouchPoints: 5, standalone: true, storage: { persist } })
    expect(persist).toHaveBeenCalledTimes(1)
  })
})
