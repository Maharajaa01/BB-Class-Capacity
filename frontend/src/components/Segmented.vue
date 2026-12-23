<template>
  <div
    class="inline-grid w-full gap-1 rounded-xl bg-ink-100 p-1"
    :style="{ gridTemplateColumns: `repeat(${options.length}, minmax(0, 1fr))` }"
    role="radiogroup"
  >
    <button
      v-for="o in options"
      :key="o.value"
      type="button"
      role="radio"
      :aria-checked="model === o.value"
      class="min-h-[38px] rounded-lg px-2.5 py-1.5 text-center text-[13px] font-medium transition active:scale-[.98]"
      :class="model === o.value ? 'bg-white text-ink-900 shadow-sm' : 'text-ink-500 hover:text-ink-800'"
      @click="model = o.value"
    >
      <span class="block leading-tight">{{ o.label }}</span>
      <span v-if="o.hint" class="mt-0.5 block text-2xs font-normal leading-tight text-ink-500">{{ o.hint }}</span>
    </button>
  </div>
</template>

<script setup>
const model = defineModel({ type: [String, Number], required: true })
defineProps({ options: { type: Array, required: true } })
</script>
