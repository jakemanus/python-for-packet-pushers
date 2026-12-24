// iPhones lay the keyboard over the page instead of shrinking it, which hides the main button at the bottom.
// This keeps --keyboard set to the height covered, and .dock lifts itself by that much.

type Viewport = Pick<VisualViewport, 'height' | 'offsetTop' | 'scale' | 'addEventListener'>

export function trackKeyboard(viewport: Viewport | null = window.visualViewport, pageHeight = () => window.innerHeight) {
  if (!viewport) return
  const update = () => {
    // zoomed in, the visible part is small for another reason
    const covered = viewport.scale > 1 ? 0 : pageHeight() - viewport.height - viewport.offsetTop
    document.documentElement.style.setProperty('--keyboard', `${Math.max(0, Math.round(covered))}px`)
  }
  viewport.addEventListener('resize', update)
  viewport.addEventListener('scroll', update)
}
