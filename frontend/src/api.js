// Thin wrapper over Frappe's /api/method endpoint with readable errors.

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}

function serverMessage(data) {
  try {
    if (data._server_messages) {
      const messages = JSON.parse(data._server_messages).map((m) => JSON.parse(m).message)
      return messages.join('\n').replace(/<[^>]+>/g, '')
    }
  } catch {
    /* fall through */
  }
  if (data.exception) return String(data.exception).split(':').slice(1).join(':').trim()
  return null
}

export async function api(method, params = {}) {
  if (!navigator.onLine) {
    throw new ApiError('You are offline. Connect to the internet and try again.', 0)
  }
  const response = await fetch(`/api/method/${method}`, {
    method: 'POST',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json',
      'X-Frappe-CSRF-Token': window.csrf_token,
    },
    body: JSON.stringify(params),
  })
  const data = await response.json().catch(() => ({}))
  if (response.status === 401 || (response.status === 403 && data.exc_type === 'CSRFTokenError')) {
    if (window.location.pathname.startsWith('/class-capacity/login')) throw new ApiError('Sign in to continue.', response.status)
    const here = (window.location.pathname.replace(/^\/class-capacity/, '') || '/') + window.location.search
    window.location.href = here === '/' ? '/class-capacity/login' : `/class-capacity/login?redirect=${encodeURIComponent(here)}`
    throw new ApiError('Your session has ended. Sign in again.', response.status)
  }
  if (!response.ok) {
    throw new ApiError(serverMessage(data) || `The server could not complete this (error ${response.status}).`, response.status)
  }
  return data.message
}
