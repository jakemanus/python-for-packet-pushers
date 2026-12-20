import { expect, test } from '@playwright/test'

test('a guest solves the lesson 1 code step with real Python', async ({ page }) => {
  test.setTimeout(90_000) // first Pyodide load downloads ~10 MB
  await page.goto('./')
  await page.getByRole('button', { name: /start: print and variables/i }).click()
  await page.getByRole('button', { name: /continue/i }).click() // explain
  for (let i = 0; i < 5; i++) await page.getByRole('button', { name: /skip for now/i }).click() // tap steps arrive in #6

  const editor = page.getByRole('textbox', { name: /your code/i })
  await expect(editor).toHaveValue(/msg = None/)

  // First try as given: a real failing check from Python.
  await page.getByRole('button', { name: /^check$/i }).click()
  await expect(page.getByText(/check failed/i)).toBeVisible({ timeout: 60_000 })

  // A real Python error points at the right line.
  await editor.fill('device = "spine2"\nasn = 65001\nmsg = f"{devce} uses AS{asn}"\n')
  await page.getByRole('button', { name: /^check$/i }).click()
  await expect(page.getByText(/NameError on line 3/)).toBeVisible()

  await editor.fill('device = "spine2"\nasn = 65001\nmsg = f"{device} uses AS{asn}"\nprint(msg)\n')
  await page.getByRole('button', { name: /^check$/i }).click()
  await expect(page.getByText(/all checks passed/i)).toBeVisible()
  await expect(page.getByText('spine2 uses AS65001', { exact: true })).toBeVisible()

  await page.getByRole('button', { name: /finish lesson/i }).click()
  await expect(page.getByRole('listitem', { name: 'Print and variables, done' })).toBeVisible()

  // Progress survives a reload (stored on the device).
  await page.reload()
  await expect(page.getByRole('listitem', { name: 'Print and variables, done' })).toBeVisible()
})
