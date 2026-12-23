import { reactive } from 'vue'

const items = reactive([])
let nextId = 1

export function useToast() {
  function dismiss(id) {
    const idx = items.findIndex((t) => t.id === id)
    if (idx >= 0) items.splice(idx, 1)
  }

  function show(message, tone = 'success', duration = 3200) {
    const id = nextId++
    items.push({ id, message, tone })
    if (duration > 0) {
      window.setTimeout(() => dismiss(id), duration)
    }
    return id
  }

  return {
    items,
    dismiss,
    show,
    success: (msg) => show(msg, 'success'),
    error: (msg) => show(msg, 'error', 4800),
    info: (msg) => show(msg, 'info'),
  }
}
