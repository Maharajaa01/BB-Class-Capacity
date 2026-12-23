import { computed, ref } from 'vue'

// Chrome/Edge/Android fire beforeinstallprompt; iOS Safari needs manual steps.
const promptEvent = ref(null)
const installed = ref(
  window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true,
)
window.addEventListener('beforeinstallprompt', (event) => {
  event.preventDefault()
  promptEvent.value = event
})
window.addEventListener('appinstalled', () => {
  installed.value = true
  promptEvent.value = null
})

const isIOS = /iphone|ipad|ipod/i.test(navigator.userAgent)

export function useInstall() {
  return {
    installed,
    canPrompt: computed(() => Boolean(promptEvent.value)),
    showIOSHint: computed(() => isIOS && !installed.value),
    async install() {
      if (!promptEvent.value) return
      promptEvent.value.prompt()
      await promptEvent.value.userChoice
      promptEvent.value = null
    },
  }
}
