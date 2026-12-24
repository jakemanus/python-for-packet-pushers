// Playing lesson 1 in a real browser, shared by the end-to-end tests.
import { type Page, expect } from '@playwright/test'

/** Wait for the code step's verdict; on a fail, say what Python said and what the editor held. */
export async function expectPass(page: Page) {
  const head = page.locator('.result__head')
  await expect(head).toBeVisible({ timeout: 60_000 })
  if (!/all checks passed/i.test(await head.innerText())) {
    const result = await page.locator('.result').first().innerText()
    const code = await page.locator('.cm-content').innerText()
    throw new Error(`code step failed:\n${result}\n--- editor ---\n${code}`)
  }
}

/** Empty the editor the way a person would: select all, delete. */
export async function clearEditor(page: Page) {
  const editor = page.getByRole('textbox', { name: /your code/i })
  await editor.click()
  if (await page.evaluate(() => navigator.userAgent.includes('iPhone'))) {
    // Playwright's WebKit doesn't select all from the keyboard as an iPhone; there you'd use the touch menu anyway
    await editor.fill('')
  } else {
    await page.keyboard.press('ControlOrMeta+a')
    await page.keyboard.press('Delete')
  }
  await expect(editor.locator('.cm-line')).toHaveCount(1)
  await expect(editor).toHaveText('')
}

/** Replace everything in the editor. fill() alone can leave the starter behind on CI's Chromium. */
export async function replaceCode(page: Page, text: string) {
  const editor = page.getByRole('textbox', { name: /your code/i })
  await clearEditor(page)
  await editor.fill(text)
  await expect(editor.locator('.cm-line')).toHaveCount(text.split('\n').length)
}

export const check = (page: Page) => page.getByRole('button', { name: /^check$/i }).click()
export const next = async (page: Page) => {
  await expect(page.getByRole('status')).toContainText(/correct/i)
  await page.getByRole('button', { name: /continue/i }).click()
}

/** Lesson 1's keyboard-free steps, answered by tapping only. */
export async function solveTapSteps(page: Page) {
  await page.getByRole('button', { name: 'spine1 is up' }).click()
  await check(page)
  await next(page)

  await page.getByRole('button', { name: 'f', exact: true }).click()
  await page.getByRole('button', { name: '{vlan}', exact: true }).click()
  await check(page)
  await next(page)

  // reorder: swapping the two assignments still prints the same, and real Python agrees
  await page.getByRole('button', { name: 'peer = "10.1.1.2"' }).click()
  await page.getByRole('button', { name: 'asn = 65001' }).click()
  await page.getByRole('button', { name: /^print\(f"neighbor/ }).click()
  await check(page)
  await expect(page.getByRole('status')).toContainText(/correct/i, { timeout: 60_000 })
  await page.getByRole('button', { name: /continue/i }).click()

  // another way: two styles build the same msg, one is a TypeError
  const call = (code: string, name: RegExp) => page.getByRole('group', { name: code }).getByRole('button', { name }).click()
  await call('msg = device + " uses AS" + str(asn)', /same/i)
  await call('msg = "{} uses AS{}".format(device, asn)', /same/i)
  await call('msg = device + " uses AS" + asn', /different/i)
  await check(page)
  await next(page)

  await page.getByRole('button', { name: /^line 3:/i }).click()
  await check(page)
  await next(page)
}

/** From the home screen: lesson 1 up to its code step, by tapping. */
export async function playToCodeStep(page: Page) {
  await page.getByRole('button', { name: /start: print and variables/i }).click()
  await page.getByRole('button', { name: /continue/i }).click() // explain
  await solveTapSteps(page)
}

/** Lesson 1 from the home screen to its last celebration, code step included. */
export async function finishLesson1(page: Page) {
  await playToCodeStep(page)
  await replaceCode(page, 'device = "spine2"\nasn = 65001\nmsg = f"{device} uses AS{asn}"')
  await check(page)
  await expectPass(page)
  await page.getByRole('button', { name: /finish lesson/i }).click()
  await expect(page.getByRole('dialog', { name: /lesson complete/i })).toBeVisible()
  await closeCelebrations(page)
}

export async function closeCelebrations(page: Page) {
  while (await page.getByRole('dialog').count()) await page.getByRole('dialog').getByRole('button', { name: /continue/i }).click()
}
