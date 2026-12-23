<template>
  <div class="mx-auto flex max-w-sm flex-col items-center px-6 py-12 text-center">
    <div class="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-ink-100 text-ink-500">
      <component :is="icon" class="h-6 w-6" aria-hidden="true" />
    </div>
    <p class="text-[15px] font-semibold text-ink-900">{{ title }}</p>
    <p v-if="message" class="mt-1 text-[13px] leading-relaxed text-ink-500">{{ message }}</p>
    <div v-if="$slots.default" class="mt-5"><slot /></div>
  </div>
</template>

<script setup>
defineProps({
  icon: { type: [Object, Function], required: true },
  title: { type: String, required: true },
  message: { type: String, default: '' },
})
</script>
