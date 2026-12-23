<template>
  <Teleport to="body">
    <Transition
      enter-active-class="transition duration-150 ease-out"
      enter-from-class="opacity-0"
      leave-active-class="transition duration-100 ease-in"
      leave-to-class="opacity-0"
    >
      <div
        v-if="open"
        class="fixed inset-0 z-[70] flex items-end justify-center bg-ink-900/40 p-4 backdrop-blur-[2px] sm:items-center"
        role="dialog"
        aria-modal="true"
        :aria-labelledby="titleId"
        @click.self="!loading && (open = false)"
      >
        <div class="w-full max-w-md animate-scale-in rounded-2xl border border-ink-200/80 bg-white p-5 shadow-pop">
          <div class="flex items-start gap-3">
            <span
              class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl"
              :class="danger ? 'bg-rose-50 text-rose-600' : 'bg-brand-50 text-brand-600'"
            >
              <IconAlert v-if="danger" class="h-5 w-5" aria-hidden="true" />
              <IconInfo v-else class="h-5 w-5" aria-hidden="true" />
            </span>
            <div class="min-w-0 flex-1">
              <h2 :id="titleId" class="text-[16px] font-semibold text-ink-900">{{ title }}</h2>
              <div class="mt-1 text-[13px] leading-relaxed text-ink-600"><slot /></div>
            </div>
          </div>
          <div class="mt-5 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
            <button type="button" class="btn-ghost" :disabled="loading" @click="open = false">Cancel</button>
            <button
              type="button"
              class="btn"
              :class="danger ? 'bg-rose-600 text-white shadow-sm hover:bg-rose-700' : 'bg-brand-600 text-white shadow-sm hover:bg-brand-700'"
              :disabled="loading"
              @click="$emit('confirm')"
            >
              <IconLoader v-if="loading" class="h-4 w-4 animate-spin" aria-hidden="true" />
              {{ confirmLabel }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { onBeforeUnmount, watch } from 'vue'
import IconAlert from '~icons/lucide/triangle-alert'
import IconInfo from '~icons/lucide/info'
import IconLoader from '~icons/lucide/loader-2'

const open = defineModel({ type: Boolean, default: false })
const props = defineProps({
  title: { type: String, required: true },
  confirmLabel: { type: String, required: true },
  loading: Boolean,
  danger: Boolean,
})
defineEmits(['confirm'])

const titleId = `confirm-${Math.random().toString(36).slice(2, 8)}`

function onKey(e) {
  if (e.key === 'Escape' && open.value && !props.loading) open.value = false
}
watch(open, (val) => {
  if (val) window.addEventListener('keydown', onKey)
  else window.removeEventListener('keydown', onKey)
})
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>
