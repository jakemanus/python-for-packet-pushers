import { readFile } from 'node:fs/promises'
import { type Page, expect, test } from '@playwright/test'
import { check, expectPass, next, replaceCode } from './lesson1'

const editor = async (page: Page, label: string, text: string) => {
  const box = page.getByRole('textbox', { name: label, exact: true })
  await box.click()
  await box.fill(text)
  await expect(box).toContainText(text.split('\n')[0])
}

test('write a lesson, fix what is wrong, play it, and get its Python file', async ({ page }) => {
  test.setTimeout(150_000)
  await page.goto('./')
  await page.getByRole('button', { name: /my lessons/i }).click()
  await page.getByRole('button', { name: /new lesson/i }).click()
  await page.getByLabel('Lesson title').fill('VLAN names')

  await page.getByRole('button', { name: /^step 1: explain/i }).click()
  await page.getByLabel('Explanation', { exact: true }).fill('A VLAN has a **number**, like `10`.')
  await page.getByRole('button', { name: /back to the lesson/i }).click()

  await page.getByRole('button', { name: /^predict/i }).click()
  await page.getByLabel('Question').fill('What does this print?')
  await editor(page, 'Starting code (optional)', 'vlan = 10')
  await editor(page, 'Code', 'print(vlan + 1)')
  await page.getByRole('button', { name: /add a wrong answer/i }).click()
  await page.getByLabel('Wrong answer 1', { exact: true }).fill('101')
  await page.getByRole('button', { name: /back to the lesson/i }).click()

  // the code step is still empty
  await page.getByRole('button', { name: /check and play/i }).click()
  await page.getByRole('button', { name: /step 3: write the question/i }).click({ timeout: 60_000 })
  await page.getByLabel('Question').fill('Set `name` to the text `vlan10`.')
  await editor(page, 'Solution', 'name = "vlan10"')
  await page.getByLabel('Variables to check').fill('name')
  await page.getByRole('button', { name: /back to the lesson/i }).click()

  await page.getByRole('button', { name: /check and play/i }).click()
  await expect(page.getByText('A VLAN has a number, like 10.')).toBeVisible({ timeout: 60_000 })
  await page.getByRole('button', { name: /continue/i }).click()
  await expect(page.getByLabel('Already set for you')).toContainText('vlan = 10')
  await page.getByRole('button', { name: '11', exact: true }).click()
  await check(page)
  await next(page)
  await replaceCode(page, 'name = "vlan10"')
  await check(page)
  await expectPass(page)
  await page.getByRole('button', { name: /finish lesson/i }).click()

  const download = page.waitForEvent('download')
  await page.getByRole('button', { name: /get the python file/i }).click()
  const file = await download
  expect(file.suggestedFilename()).toBe('vlan_names.py')
  expect(await readFile(await file.path(), 'utf8')).toContain('LESSON = Lesson(')

  await page.reload() // saved before it was played
  await page.getByRole('button', { name: /my lessons/i }).click()
  await expect(page.getByRole('button', { name: 'Edit VLAN names' })).toBeVisible()
})
