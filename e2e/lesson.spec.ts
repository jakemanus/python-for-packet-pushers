import { devices, expect, test } from '@playwright/test'
import { check, closeCelebrations, expectPass, next, playToCodeStep, replaceCode } from './lesson1'

test('a guest finishes lesson 1 by tapping and writing real Python', async ({ page }) => {
  test.setTimeout(150_000) // first Pyodide load downloads ~10 MB
  await page.goto('./')
  await playToCodeStep(page)

  const editor = page.getByRole('textbox', { name: /your code/i })
  await expect(editor).toContainText('msg = None')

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
  await expect(page.getByRole('region', { name: /other ways to write it/i })).toBeVisible()

  await page.getByRole('button', { name: /finish lesson/i }).click()
  await expect(page.getByRole('dialog', { name: /lesson complete/i })).toContainText(/\+\d+ XP/)
  await closeCelebrations(page)
  await expect(page.getByRole('listitem', { name: 'Print and variables, done' })).toBeVisible()

  // Test out of the rest of Access with the real quiz, graded by real Python where it needs to be
  await page.getByRole('button', { name: /test out of access/i }).click()
  await page.getByRole('button', { name: 'leaf3 trunk allows 30' }).click()
  await check(page)
  await next(page)
  await page.getByRole('button', { name: 'errdisabled', exact: true }).click()
  await check(page)
  await next(page)
  await page.getByRole('button', { name: 'int', exact: true }).click()
  await page.getByRole('button', { name: '+', exact: true }).click()
  await check(page)
  await next(page)
  for (const line of [/^down = \[\]/, /^for line/, /^port, state/, /^if state/, /^down\.append/, /^print\(down\)/])
    await page.getByRole('button', { name: line }).click()
  await check(page)
  await next(page)
  await page.getByRole('button', { name: /^line 2:/i }).click()
  await check(page)
  await next(page)
  await replaceCode(
    page,
    'text = """Et1 server-a connected\nEt2 server-b notconnect\nEt3 uplink connected\nEt4 server-c errdisabled"""\nbad = [l.split()[0] for l in text.splitlines() if l.split()[-1] != "connected"]\n',
  )
  await check(page)
  await expectPass(page)
  await page.getByRole('button', { name: /finish quiz/i }).click()
  await expect(page.getByRole('dialog', { name: /tested out of access/i })).toContainText('6 of 6 right')
  await closeCelebrations(page)
  await expect(page.getByRole('button', { name: /access, done/i })).toBeVisible()

  // Finishing Access brings in the first recall drill; solve its level 1 with real Python
  await page.getByRole('button', { name: /review: 1 card/i }).click()
  await expect(page.getByText(/ports not connected/i)).toBeVisible()
  await replaceCode(
    page,
    'def solve(text):\n    results = []\n    for line in text.splitlines():\n        if not line.strip() or line.startswith("Port"):\n            continue\n        parts = line.split()\n        if parts[1] != "connected":\n            results.append(parts[0])\n    return results\n',
  )
  await page.getByRole('button', { name: /^check$/i }).click()
  await expectPass(page)
  await page.getByRole('button', { name: /finish lesson/i }).click()
  await expect(page.getByRole('dialog', { name: /review done/i })).toContainText('+15 XP')
  await closeCelebrations(page)
  await expect(page.getByRole('button', { name: /review:/i })).toHaveCount(0)

  // The daily ticket opened too. Which one depends on today's date, so solve it from its own shown answer.
  const ticket = page.getByRole('region', { name: /incident ticket/i })
  await ticket.getByRole('button', { name: /open ticket/i }).click()
  await page.getByRole('button', { name: /run checks/i }).click()
  await page.getByRole('button', { name: /show answer/i }).click({ timeout: 60_000 })
  await replaceCode(page, (await page.locator('.help__answer pre').textContent()) ?? '')
  await page.getByRole('button', { name: /run checks/i }).click()
  await expect(page.getByText(/ticket closed/i)).toBeVisible({ timeout: 60_000 })
  await page.getByRole('button', { name: /back to the map/i }).click()
  await expect(page.getByRole('dialog', { name: /ticket closed/i })).toContainText('+12 XP')
  await closeCelebrations(page)
  await expect(ticket).toContainText(/next one opens at midnight/i)

  // Progress survives a reload (stored on the device).
  await page.reload()
  await expect(page.getByRole('button', { name: /access, done/i })).toBeVisible()
  await expect(page.getByRole('button', { name: /continue: the core pattern/i })).toBeVisible()
})

test('the phone editor: typing, auto-indent, auto-close and the key bar', async ({ page }) => {
  test.setTimeout(90_000)
  await page.goto('./')
  await playToCodeStep(page)

  const editor = page.getByRole('textbox', { name: /your code/i })
  await editor.click()
  await page.keyboard.press('ControlOrMeta+a')
  await page.keyboard.press('Delete')
  // type like a person: Android's keyboard path handles Enter a beat after the key
  await page.keyboard.type('device = "spine2"\nasn = 65001\nif asn:\nmsg = f"{device} uses AS{asn}"', { delay: 40 })
  // the body of the if was indented for us, and quotes/braces were closed as we typed over them
  await expect(editor).toContainText('if asn:    msg = f"{device} uses AS{asn}"')
  await page.keyboard.press('Enter')
  await expect(editor.locator('.cm-line')).toHaveCount(5) // Android applies Enter a beat later
  await page.keyboard.press('Shift+Tab')
  // print(msg) from the key bar: brackets close and step over
  await page.keyboard.type('print', { delay: 40 })
  await page.getByRole('button', { name: 'Insert (' }).click()
  await page.keyboard.type('msg', { delay: 40 })
  await page.getByRole('button', { name: 'Insert )' }).click()
  await expect(editor.locator('.cm-line').nth(4)).toHaveText('print(msg)')

  await check(page)
  await expect(page.getByText(/all checks passed/i)).toBeVisible({ timeout: 60_000 })
  await expect(page.getByText('spine2 uses AS65001', { exact: true })).toBeVisible()
})

const { defaultBrowserType: _chromium, ...desktop } = devices['Desktop Chrome']

test.describe('on a PC', () => {
  test.use(desktop)

  test('Ctrl+Enter checks your code', async ({ page }) => {
    test.setTimeout(90_000)
    await page.goto('./')
    await playToCodeStep(page)
    const editor = page.getByRole('textbox', { name: /your code/i })
    await editor.click()
    await page.keyboard.press('ControlOrMeta+a')
    await page.keyboard.type('device = "spine2"\nasn = 65001\nmsg = f"{device} uses AS{asn}')
    await page.keyboard.press('ControlOrMeta+Enter')
    await expect(page.getByText(/all checks passed/i)).toBeVisible({ timeout: 60_000 })
  })
})
