<template>
  <div
    v-if="message"
    role="alert"
    class="flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-[13px] text-rose-700"
  >
    <IconAlertTriangle class="mt-0.5 h-4 w-4 shrink-0 text-rose-600" aria-hidden="true" />
    <span class="whitespace-pre-line">{{ message }}</span>
  </div>
</template>

<script setup>
import IconAlertTriangle from '~icons/lucide/circle-alert'

defineProps({ message: { type: String, default: '' } })
</script>
