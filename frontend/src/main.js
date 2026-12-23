import { createApp } from 'vue'
import { FrappeUI } from 'frappe-ui'
import './index.css'
import App from './App.vue'
import router from './router'
import { registerServiceWorker } from '@/composables/useUpdate'

const app = createApp(App).use(router).use(FrappeUI, { socketio: false })
// Mount once the first route is known, so the sign-in screen never flashes the app shell.
router.isReady().then(() => app.mount('#app'))

// Installable app: the worker caches the app shell and static files only (see public/pwa/sw.js).
registerServiceWorker()
