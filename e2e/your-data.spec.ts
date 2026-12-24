import { readFile } from 'node:fs/promises'
import { expect, test } from '@playwright/test'

test('export my data downloads a JSON file', async ({ page }) => {
  await page.goto('./')
  await page.getByRole('button', { name: /casual/i }).click() // something to export
  await page.getByRole('button', { name: /profile:/i }).click()
  const download = page.waitForEvent('download')
  await page.getByRole('button', { name: /export my data/i }).click()
  const file = await download
  expect(file.suggestedFilename()).toMatch(/^python-for-packet-pushers-\d{4}-\d\d-\d\d\.json$/)
  const data = JSON.parse(await readFile(await file.path(), 'utf8'))
  expect(data.events.map((e: { type: string }) => e.type)).toEqual(['goal_set'])
})

test('the privacy page opens from the app, even offline, and leads back', async ({ page, context }) => {
  await page.goto('./')
  await page.evaluate(async () => void (await navigator.serviceWorker.ready))
  await page.reload() // now served by the service worker, which must not answer with the app itself
  await context.setOffline(true)
  await page.getByRole('link', { name: /privacy/i }).click()
  await expect(page.getByRole('heading', { level: 1, name: /privacy/i })).toBeVisible()
  await page.getByRole('link', { name: /back to the app/i }).click()
  await expect(page.getByRole('list', { name: /skill map/i })).toBeVisible()
})
