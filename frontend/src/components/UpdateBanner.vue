<template>
  <Transition
    enter-active-class="transition duration-200 ease-out"
    enter-from-class="translate-y-4 opacity-0"
    leave-active-class="transition duration-150 ease-in"
    leave-to-class="opacity-0"
  >
    <div
      v-if="updateReady"
      role="status"
      class="fixed inset-x-3 bottom-[calc(env(safe-area-inset-bottom)+5.25rem)] z-[60] mx-auto flex max-w-md items-center gap-3 rounded-2xl border border-ink-800 bg-ink-900 px-4 py-3 text-white shadow-pop md:inset-x-auto md:bottom-6 md:right-6"
    >
      <span class="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-brand-600 text-white">
        <IconRefresh class="h-4 w-4" aria-hidden="true" />
      </span>
      <p class="min-w-0 flex-1 text-[13px]">
        <span class="block font-semibold">Update available</span>
        <span class="block text-ink-300">A newer version is ready.</span>
      </p>
      <button
        type="button"
        class="inline-flex h-9 shrink-0 items-center gap-1.5 rounded-xl bg-white px-3.5 text-[13px] font-semibold text-ink-900 transition hover:bg-ink-100 disabled:opacity-70"
        :disabled="updating"
        @click="update"
      >
        <span v-if="updating" class="h-3.5 w-3.5 animate-spin rounded-full border-2 border-current border-r-transparent" aria-hidden="true" />
        Update
      </button>
    </div>
  </Transition>
</template>

<script setup>
import { ref } from 'vue'
import IconRefresh from '~icons/lucide/refresh-cw'
import { applyUpdate, updateReady } from '@/composables/useUpdate'

const updating = ref(false)
function update() {
  updating.value = true
  applyUpdate()
}
</script>
