<template>
  <div role="alert" class="card flex flex-col items-center px-6 py-12 text-center">
    <div class="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-rose-50 text-rose-600">
      <IconCloudOff class="h-6 w-6" aria-hidden="true" />
    </div>
    <p class="text-[15px] font-semibold text-ink-900">Unable to load data</p>
    <p class="mt-1 max-w-sm text-[13px] text-ink-500">{{ message }}</p>
    <button type="button" class="btn-ghost mt-5" @click="$emit('retry')">Try again</button>
  </div>
</template>

<script setup>
import IconCloudOff from '~icons/lucide/cloud-off'

defineProps({ message: { type: String, required: true } })
defineEmits(['retry'])
</script>
