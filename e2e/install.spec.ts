import { expect, test } from '@playwright/test'

test('home screen shows the real course on a phone', async ({ page }) => {
  await page.goto('./')
  await expect(page.getByRole('heading', { name: /python for packet pushers/i })).toBeVisible()
  await expect(page.getByRole('list', { name: /skill map/i }).getByRole('button', { name: /access/i })).toBeVisible()
  await expect(page.getByRole('button', { name: /start: print and variables/i })).toBeVisible()
})

test('app is installable: manifest and service worker', async ({ page, request }) => {
  await page.goto('./')
  const href = await page.locator('link[rel="manifest"]').getAttribute('href')
  expect(href).toBeTruthy()
  const manifest = await (await request.get(new URL(href!, page.url()).toString())).json()
  expect(manifest.name).toBe('Python for Packet Pushers')
  expect(manifest.display).toBe('standalone')
  expect(manifest.icons.some((i: { sizes: string }) => i.sizes === '512x512')).toBe(true)
  const registered = await page.evaluate(async () => {
    const reg = await navigator.serviceWorker.ready
    return Boolean(reg.active)
  })
  expect(registered).toBe(true)
})
