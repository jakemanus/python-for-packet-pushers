import { expect, test } from '@playwright/test'

test('home screen shows the real course on a phone', async ({ page }) => {
  await page.goto('./')
  await expect(page.getByRole('heading', { name: /python for packet pushers/i })).toBeVisible()
  await expect(page.getByRole('list', { name: /skill map/i }).getByRole('button', { name: /access/i })).toBeVisible()
  await expect(page.getByRole('button', { name: /start: print and variables/i })).toBeVisible()
})

test('Chrome agrees the app can be installed, with icons that are what they say', async ({ page, context, baseURL }) => {
  await page.goto('./')
  await page.evaluate(async () => void (await navigator.serviceWorker.ready))
  const cdp = await context.newCDPSession(page)
  const { installabilityErrors } = await cdp.send('Page.getInstallabilityErrors')
  // Playwright's pages are all incognito, where Chrome never installs apps; anything else is ours to fix
  expect(installabilityErrors.map((e) => e.errorId).filter((id) => id !== 'in-incognito')).toEqual([])

  const href = await page.locator('link[rel="manifest"]').getAttribute('href')
  const manifest = await (await page.request.get(new URL(href!, page.url()).href)).json()
  expect(manifest).toMatchObject({ name: 'Python for Packet Pushers', display: 'standalone', id: new URL(baseURL!).pathname })
  expect(manifest.icons.map((i: { purpose?: string }) => i.purpose ?? 'any')).toEqual(['any', 'any', 'maskable'])
  for (const icon of manifest.icons as { src: string; sizes: string }[]) {
    const size = await page.evaluate(async (src) => {
      const img = new Image()
      img.src = src
      await img.decode()
      return `${img.naturalWidth}x${img.naturalHeight}`
    }, new URL(icon.src, new URL(href!, page.url())).href)
    expect(size).toBe(icon.sizes)
  }
})
