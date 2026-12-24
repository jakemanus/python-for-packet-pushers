import { expect, test } from '@playwright/test'
import { preview } from 'vite'
import { finishLesson1 } from './lesson1'

// Runs its own copy of the site so it can switch the server off: nothing can sneak through to a network.
test('after one visit, a whole lesson with real Python works with the server gone', async ({ context }) => {
  test.setTimeout(180_000)
  const server = await preview({ base: process.env.BASE_PATH ?? '/', preview: { port: 4199, strictPort: true, open: false } })
  const url = server.resolvedUrls!.local[0]
  try {
    const visit = await context.newPage()
    await visit.goto(url)
    // the visitor only looks at the home screen; everything a lesson needs must be saved by itself
    await visit.evaluate(async () => void (await navigator.serviceWorker.ready))
    await visit.close()
  } finally {
    await server.close()
  }

  const page = await context.newPage()
  await page.goto(url)
  await finishLesson1(page)
  await expect(page.getByRole('listitem', { name: 'Print and variables, done' })).toBeVisible()

  await page.reload()
  await expect(page.getByRole('listitem', { name: 'Print and variables, done' })).toBeVisible()
})
