// Service worker for the Class Capacity PWA. Served by bb_classcapacity.pwa.service_worker
// so that its scope covers /class-capacity.
//
// It caches the app shell and the built static assets only. API responses are never
// cached, and changes to rooms always need the server: nothing is queued offline.
//
// __BUILD__ is replaced by the server with a value that changes on every frontend build, so
// each build is a new worker. A new worker waits until the user taps "Update" in the app,
// so nobody loses a half-filled form to a background reload.

const BUILD = '__BUILD__'
const CACHE = `bb-classcapacity-${BUILD}`
const SHELL_KEY = '/class-capacity'
const ASSETS = '/assets/bb_classcapacity/'
const MAX_ASSETS = 120

const OFFLINE_PAGE = `<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Offline</title>
<body style="font-family:system-ui,sans-serif;background:#F6F7F5;color:#1F2A2E;display:grid;place-items:center;height:100vh;margin:0">
<div style="text-align:center;padding:24px"><h1 style="font-size:20px">You are offline</h1>
<p>Connect to the internet and open Class Capacity again.</p>
<button onclick="location.reload()" style="height:44px;padding:0 20px;border:0;border-radius:6px;background:#1F2A2E;color:#fff;font-size:16px">Try again</button></div>`

self.addEventListener('install', () => {
  // The very first worker has nothing to replace: take over straight away.
  if (!self.registration.active) self.skipWaiting()
})

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      for (const key of await caches.keys()) {
        if (key.startsWith('bb-classcapacity-') && key !== CACHE) await caches.delete(key)
      }
      await self.clients.claim()
    })(),
  )
})

self.addEventListener('message', (event) => {
  // Sent on sign-out: the cached shell carries the signed-in user's details.
  if (event.data === 'clear') event.waitUntil(caches.delete(CACHE))
  // Sent when the user taps "Update".
  if (event.data === 'SKIP_WAITING') self.skipWaiting()
})

async function shell(request) {
  const cache = await caches.open(CACHE)
  try {
    const response = await fetch(request)
    // Cache only a signed-in shell: never the sign-in screen, nor a redirect to it.
    const url = new URL(response.url || request.url)
    const signIn = response.redirected || url.pathname.replace(/\/$/, '') === '/class-capacity/login'
    if (response.ok && response.type === 'basic' && !signIn) cache.put(SHELL_KEY, response.clone())
    return response
  } catch {
    return (await cache.match(SHELL_KEY)) || new Response(OFFLINE_PAGE, { headers: { 'Content-Type': 'text/html' } })
  }
}

async function asset(request) {
  const cache = await caches.open(CACHE)
  const cached = await cache.match(request)
  if (cached) return cached
  const response = await fetch(request)
  if (response.ok) {
    cache.put(request, response.clone())
    const keys = await cache.keys()
    // File names are hashed per build; drop the oldest once old builds pile up.
    for (const key of keys.slice(0, Math.max(0, keys.length - MAX_ASSETS))) {
      if (!key.url.endsWith(SHELL_KEY)) cache.delete(key)
    }
  }
  return response
}

self.addEventListener('fetch', (event) => {
  const { request } = event
  if (request.method !== 'GET') return
  const url = new URL(request.url)
  if (url.origin !== self.location.origin) return
  if (request.mode === 'navigate' && (url.pathname === '/class-capacity' || url.pathname.startsWith('/class-capacity/'))) {
    event.respondWith(shell(request))
  } else if (url.pathname.startsWith(ASSETS)) {
    event.respondWith(asset(request))
  }
  // Everything else, including /api, goes straight to the network.
})
