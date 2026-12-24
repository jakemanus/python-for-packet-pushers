import { type APIRequestContext, devices, expect, test } from '@playwright/test'
import { finishLesson1 } from './lesson1'

const MAILBOX = 'http://127.0.0.1:54324/api/v1' // Mailpit, which catches the local Supabase's emails

async function emailTo(request: APIRequestContext, email: string): Promise<string> {
  let id = ''
  await expect(async () => {
    const found = await (await request.get(`${MAILBOX}/search`, { params: { query: `to:"${email}"` } })).json()
    id = found.messages[0].ID
  }).toPass({ timeout: 15_000 })
  return (await (await request.get(`${MAILBOX}/message/${id}`)).json()).HTML
}

async function signInLink(request: APIRequestContext, email: string): Promise<string> {
  const HTML = await emailTo(request, email)
  return /href="([^"]+)"/.exec(HTML)![1].replaceAll('&amp;', '&')
}

test('a guest finishes lesson 1, signs in by email, and keeps their progress', async ({ page, request, browser }) => {
  test.setTimeout(150_000)
  const lesson1 = 'Print and variables, done'
  await page.goto('./')
  await finishLesson1(page)
  await expect(page.getByRole('listitem', { name: lesson1 })).toBeVisible()
  const xp = await page.getByRole('button', { name: /^profile:/i }).innerText()
  expect(xp).toMatch(/^[1-9]\d* XP$/)

  const email = `journey-${Date.now()}@example.com`
  await page.getByRole('button', { name: /^profile:/i }).click()
  await page.getByRole('textbox', { name: /email/i }).fill(email)
  await page.getByRole('button', { name: /email me a sign-in link/i }).click()
  await expect(page.getByRole('status')).toContainText(email)

  const uploaded = page.waitForResponse((r) => r.url().includes('/rest/v1/events') && r.request().method() === 'POST' && r.ok())
  await page.goto(await signInLink(request, email))
  await uploaded

  const expectProgress = async (on: typeof page) => {
    await expect(on.getByRole('listitem', { name: lesson1 })).toBeVisible()
    await on.getByRole('button', { name: /^profile:/i }).click()
    await expect(on.getByText(`Signed in as ${email}`)).toBeVisible()
    await expect(on.getByRole('listitem').filter({ hasText: /^\d+ XP$/ })).toHaveText(xp)
  }
  await expectProgress(page)
  await page.reload()
  await expectProgress(page)

  // and it's really on the account: the same person on a device that has never seen the app
  const { cookies, origins } = await page.context().storageState()
  const other = await browser.newContext({ storageState: { cookies, origins } }) // the sign-in, but none of the saved lessons
  const pc = await other.newPage()
  await pc.goto(page.url())
  await expectProgress(pc)
  await other.close()
})

test('in the installed iPhone app, the emailed code signs in', async ({ browser, request }) => {
  const { defaultBrowserType: _webkit, ...iphone } = devices['iPhone 15']
  const context = await browser.newContext(iphone)
  await context.addInitScript(() => Object.defineProperty(navigator, 'standalone', { value: true })) // opened from the home screen
  const page = await context.newPage()
  await page.goto('./')
  const email = `iphone-${Date.now()}@example.com`
  await page.getByRole('button', { name: /^profile:/i }).click()
  await page.getByRole('textbox', { name: /email/i }).fill(email)
  await page.getByRole('button', { name: /email me a sign-in code/i }).click()
  const code = page.getByRole('textbox', { name: /code/i })
  await expect(code).toBeVisible()
  await code.fill(/<strong>(\d{6})<\/strong>/.exec(await emailTo(request, email))![1])
  await page.getByRole('button', { name: /^sign in$/i }).click()
  await expect(page.getByText(`Signed in as ${email}`)).toBeVisible()
  await context.close()
})
