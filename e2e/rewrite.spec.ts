import { expect, test } from '@playwright/test'
import { selectAll } from './lesson1'

test('review asks for an old answer in another style, and checks the style with real Python', async ({ page }) => {
  test.setTimeout(120_000)
  await page.goto('./')
  await expect(page.getByRole('button', { name: /start: print and variables/i })).toBeVisible()
  // lesson 1's code step was solved ten days ago and answered right in review the day after
  await page.evaluate(async () => {
    const at = (daysAgo: number) => new Date(Date.now() - daysAgo * 86_400_000).toISOString()
    const db = await new Promise<IDBDatabase>((ok, no) => {
      const open = indexedDB.open('packet-pushers')
      open.onsuccess = () => ok(open.result)
      open.onerror = () => no(open.error)
    })
    const tx = db.transaction('events', 'readwrite')
    tx.objectStore('events').add({ id: 'g', type: 'goal_set', at: at(10), goal: 20 })
    tx.objectStore('events').add({ id: 'a', type: 'step_answered', at: at(10), lessonId: 'acc-l01', stepId: 'acc-l01-code', kind: 'code', correct: true, firstTry: true })
    tx.objectStore('events').add({ id: 'r', type: 'review_answered', at: at(9), cardId: 'acc-l01-code', correct: true })
    await new Promise((ok) => { tx.oncomplete = ok })
    db.close()
  })
  await page.reload()

  await page.getByRole('button', { name: /review: 1 card/i }).click()
  await expect(page.getByText(/write it another way/i)).toBeVisible()
  const editor = page.getByRole('textbox', { name: /your code/i })
  await expect(editor).toContainText('msg = f"{device} uses AS{asn}"')

  // the old answer still gives the right msg, so only the style checks fail
  await page.getByRole('button', { name: /^check$/i }).click()
  await expect(page.getByText('2 checks failed')).toBeVisible({ timeout: 60_000 })
  await expect(page.getByText('Uses .format()')).toBeVisible()
  await expect(page.getByText('got an f-string on line 4, expected none')).toBeVisible()

  await editor.click()
  await selectAll(page)
  await page.keyboard.press('Delete')
  await expect(editor).toHaveText('')
  await editor.fill('device = "spine2"\nasn = 65001\nmsg = "{} uses AS{}".format(device, asn)\n')
  await page.getByRole('button', { name: /^check$/i }).click()
  await expect(page.getByText(/all checks passed/i)).toBeVisible()
  await expect(page.getByRole('region', { name: /before and after/i })).toContainText('f"{device} uses AS{asn}"')
  await page.getByRole('button', { name: /finish lesson/i }).click()
  await expect(page.getByRole('dialog', { name: /review done/i })).toContainText('+15 XP')
})
