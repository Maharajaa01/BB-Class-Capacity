// Values the server renders into the page (see www/class_capacity.py get_boot).
import { ApiError } from '@/api'

const user = window.boot_user || { name: 'Guest', full_name: 'Guest', roles: [], has_access: false, can_edit: false }

export const BASE = '/class-capacity'
export const LOGIN_PATH = `${BASE}/login`

export const session = {
  user,
  canEdit: () => Boolean(user.can_edit),
}

/** Only in-app paths after sign-in (no open redirects). Mirrors www/class_capacity.py. */
export function safeRedirect(raw) {
  const value = typeof raw === 'string' ? raw : ''
  if (!value.startsWith('/') || value.startsWith('//') || value.startsWith('/login')) return BASE
  return BASE + value
}

async function post(url, body, headers = {}) {
  try {
    return await fetch(url, {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json', ...headers },
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new ApiError('Cannot reach the server. Check your connection and try again.', 0)
  }
}

/** Sign in through Frappe's standard login (same users and passwords as the ERP). */
export async function login(usr, pwd) {
  const response = await post('/api/method/login', { usr, pwd })
  const data = await response.json().catch(() => ({}))
  if (response.status === 401) throw new ApiError('Incorrect email, username or password.', 401)
  if (response.status === 429) throw new ApiError('Too many attempts. Wait a few minutes and try again.', 429)
  if (!response.ok) throw new ApiError(data.message || `Could not sign in (error ${response.status}).`, response.status)
  if (data.verification) throw new ApiError("Your account uses two-step sign-in, which this app doesn't support yet.", 400)
}

export async function signOut() {
  navigator.serviceWorker?.controller?.postMessage('clear') // drop the cached shell with this user's details
  await post('/api/method/logout', null, window.csrf_token ? { 'X-Frappe-CSRF-Token': window.csrf_token } : {}).catch(() => {})
}

export function logout() {
  signOut().finally(() => window.location.replace(LOGIN_PATH))
}
