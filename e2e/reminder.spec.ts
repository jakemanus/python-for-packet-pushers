import { expect, test } from '@playwright/test'

// The full browser: Playwright's default headless shell is a smaller build that never shows notifications.
test.use({ channel: 'chromium' })

test('a push from the server shows as a notification', async ({ page, context, baseURL }) => {
  await context.grantPermissions(['notifications'])
  await page.goto('./')
  const scope = await page.evaluate(async () => (await navigator.serviceWorker.ready).scope)
  expect(scope).toBe(baseURL)

  // hand the service worker a message the way a push service would
  const cdp = await context.newCDPSession(page)
  const registered = new Promise<string>((resolve) =>
    cdp.on('ServiceWorker.workerRegistrationUpdated', ({ registrations }) => {
      const ours = registrations.find((r) => r.scopeURL === scope)
      if (ours) resolve(ours.registrationId)
    }),
  )
  await cdp.send('ServiceWorker.enable')
  await cdp.send('ServiceWorker.deliverPushMessage', {
    origin: new URL(scope).origin, registrationId: await registered,
    data: JSON.stringify({ title: 'Keep your 5-day streak', body: "20 XP to go to reach today's goal." }),
  })

  const shown = () =>
    page.evaluate(async () => {
      const all = await (await navigator.serviceWorker.ready).getNotifications()
      return all.map((n) => ({ title: n.title, body: n.body, icon: n.icon }))
    })
  await expect.poll(shown).toEqual([
    { title: 'Keep your 5-day streak', body: "20 XP to go to reach today's goal.", icon: `${scope}pwa-192.png` },
  ])
  for (const image of ['pwa-192.png', 'badge-96.png']) expect((await page.request.get(scope + image)).ok()).toBe(true)
})
