import { describe, expect, it } from 'vitest'
import { trackKeyboard } from './keyboard'

/** A stand-in for the browser's visual viewport: the part of the page you can see. */
class FakeViewport extends EventTarget {
  height = 800
  offsetTop = 0
  scale = 1
  show(v: Partial<{ height: number; offsetTop: number; scale: number }>) {
    Object.assign(this, v)
    this.dispatchEvent(new Event('resize'))
  }
}
const lift = () => document.documentElement.style.getPropertyValue('--keyboard')

describe('keeping the main button above the iPhone keyboard', () => {
  it('lifts by the part of the page the keyboard covers, and drops back when it closes', () => {
    const vv = new FakeViewport()
    trackKeyboard(vv, () => 800)
    vv.show({ height: 460 })
    expect(lift()).toBe('340px')
    vv.show({ height: 460, offsetTop: 100 }) // Safari scrolled the page up to show the cursor
    expect(lift()).toBe('240px')
    vv.show({ height: 800, offsetTop: 0 })
    expect(lift()).toBe('0px')
  })

  it('stays put when the browser shrinks the page itself, as Chrome on Android does', () => {
    const vv = new FakeViewport()
    trackKeyboard(vv, () => 460)
    vv.show({ height: 460 })
    expect(lift()).toBe('0px')
  })

  it('ignores pinch zoom', () => {
    const vv = new FakeViewport()
    trackKeyboard(vv, () => 800)
    vv.show({ height: 400, scale: 2 })
    expect(lift()).toBe('0px')
  })
})
