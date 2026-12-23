import { ref } from 'vue'

// A screen can replace its route title (e.g. with the room's name). Reset on every navigation.
export const pageTitle = ref('')

export function setPageTitle(title) {
  pageTitle.value = title || ''
  if (title) document.title = `${title} – BB Academy Class Capacity`
}
