import { ref } from 'vue'

// Service worker registration and the "update available" flow (same as BB Academy Inventory).
//
// Every frontend build is a new worker (the server stamps the build into sw.js). The new
// worker waits; the app shows an "Update" card, and only a tap swaps it in and reloads.

const WORKER_URL = '/api/method/bb_classcapacity.pwa.service_worker'
const SCOPE = '/class-capacity'
const CHECK_EVERY = 30 * 60 * 1000 // while the app stays open

export const updateReady = ref(false)
let waiting = null
let updateRequested = false
let reloading = false

function offer(worker) {
  waiting = worker
  updateReady.value = true
}

export function registerServiceWorker() {
  if (!('serviceWorker' in navigator) || !import.meta.env.PROD) return
  window.addEventListener('load', async () => {
    try {
      const reg = await navigator.serviceWorker.register(WORKER_URL, { scope: SCOPE })
      // Only an update has a controller already; the very first install is not an "update".
      if (reg.waiting && navigator.serviceWorker.controller) offer(reg.waiting)
      reg.addEventListener('updatefound', () => {
        const worker = reg.installing
        worker?.addEventListener('statechange', () => {
          if (worker.state === 'installed' && navigator.serviceWorker.controller) offer(worker)
        })
      })
      const check = () => reg.update().catch(() => {})
      setInterval(check, CHECK_EVERY)
      // Phones keep the installed app in the background for days: check when it comes back.
      document.addEventListener('visibilitychange', () => {
        if (document.visibilityState === 'visible') check()
      })
    } catch {
      // No worker: the app still works online, just without offline shell or update card.
    }
  })
  // Reload only when the user asked for it. The first install also fires this (clients.claim()).
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (!updateRequested || reloading) return
    reloading = true
    window.location.reload()
  })
}

export function applyUpdate() {
  updateRequested = true
  if (waiting) waiting.postMessage('SKIP_WAITING')
  else window.location.reload()
}
