// Added to the app's service worker (vite.config.ts): shows a streak reminder, and opens the app when it's tapped.
self.addEventListener('push', (event) => {
  const { title, body } = event.data.json()
  event.waitUntil(
    self.registration.showNotification(title, {
      body,
      tag: 'streak', // a new reminder replaces the last one
      icon: 'pwa-192.png',
      badge: 'badge-96.png',
    }),
  )
})

self.addEventListener('notificationclick', (event) => {
  event.notification.close()
  const open = async () => {
    const windows = await self.clients.matchAll({ type: 'window' })
    return windows[0] ? windows[0].focus() : self.clients.openWindow(self.registration.scope)
  }
  event.waitUntil(open())
})
