import { onMounted, ref, watch } from 'vue'
import { api } from '@/api'

// Last answer per call, so going back to a screen shows it at once while it refreshes.
const memory = new Map()

/**
 * Load `method` with `params()` on mount (and when `watchSource` changes).
 * Returns { data, loading, error, reload }.
 */
export function useLoad(method, params = () => ({}), watchSource = null) {
  const key = () => `${method}:${JSON.stringify(params())}`
  const data = ref(memory.get(key()) ?? null)
  const loading = ref(false)
  const error = ref('')

  async function reload(extra = {}) {
    const k = key()
    data.value = memory.get(k) ?? data.value
    loading.value = true
    error.value = ''
    try {
      const result = await api(method, { ...params(), ...extra })
      if (k === key()) {
        data.value = result
        memory.set(k, result)
      }
    } catch (e) {
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  onMounted(reload)
  if (watchSource) watch(watchSource, () => reload())
  return { data, loading, error, reload }
}

/** Forget remembered answers after a change, so no screen shows stale data. */
export function forgetLoaded() {
  memory.clear()
}
