<template>
  <Teleport to="body">
    <div
      class="pointer-events-none fixed inset-x-0 bottom-[calc(env(safe-area-inset-bottom)+5.25rem)] z-[80] flex flex-col items-center gap-2 px-4 md:bottom-6 md:items-end md:px-6"
      aria-live="polite"
      aria-atomic="false"
    >
      <TransitionGroup
        enter-active-class="transition duration-200 ease-out"
        enter-from-class="translate-y-2 opacity-0 scale-95"
        leave-active-class="transition duration-150 ease-in"
        leave-to-class="opacity-0 scale-95"
      >
        <div
          v-for="t in items"
          :key="t.id"
          role="status"
          class="pointer-events-auto flex w-full max-w-sm items-center gap-2.5 rounded-2xl border px-3.5 py-2.5 text-[13px] font-medium shadow-pop"
          :class="toneClass(t.tone)"
        >
          <component :is="toneIcon(t.tone)" class="h-4 w-4 shrink-0" aria-hidden="true" />
          <span class="min-w-0 flex-1">{{ t.message }}</span>
          <button
            type="button"
            class="grid h-6 w-6 shrink-0 place-items-center rounded-lg opacity-60 transition hover:opacity-100"
            aria-label="Dismiss"
            @click="dismiss(t.id)"
          >
            <IconX class="h-3.5 w-3.5" aria-hidden="true" />
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script setup>
import IconCheck from '~icons/lucide/circle-check'
import IconAlert from '~icons/lucide/circle-alert'
import IconInfo from '~icons/lucide/info'
import IconX from '~icons/lucide/x'
import { useToast } from '@/composables/useToast'

const { items, dismiss } = useToast()

const toneClass = (tone) => {
  if (tone === 'error') return 'border-rose-200 bg-white text-rose-700'
  if (tone === 'info') return 'border-brand-200 bg-white text-ink-900'
  return 'border-emerald-200 bg-white text-ink-900'
}
const toneIcon = (tone) => {
  if (tone === 'error') return IconAlert
  if (tone === 'info') return IconInfo
  return IconCheck
}
</script>
