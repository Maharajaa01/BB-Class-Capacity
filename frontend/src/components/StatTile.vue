<template>
  <component
    :is="interactive ? 'button' : 'div'"
    :type="interactive ? 'button' : undefined"
    :aria-pressed="interactive ? active : undefined"
    class="card flex min-w-0 items-center gap-3 p-3.5 text-left transition sm:p-4"
    :class="
      interactive && [
        'hover:border-brand-300 hover:shadow-card-hover active:scale-[.98]',
        active && '!border-brand-500 ring-2 ring-brand-500/20',
      ]
    "
  >
    <span
      v-if="icon"
      class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl"
      :class="iconTone"
    >
      <component :is="icon" class="h-5 w-5" aria-hidden="true" />
    </span>
    <div class="min-w-0 flex-1">
      <p class="tabular truncate text-xl font-semibold leading-tight text-ink-900 sm:text-2xl">{{ value }}</p>
      <p class="mt-0.5 truncate text-xs font-medium text-ink-500">{{ label }}</p>
      <p v-if="hint" class="truncate text-2xs text-ink-400">{{ hint }}</p>
    </div>
  </component>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  label: { type: String, required: true },
  value: { type: [String, Number], required: true },
  hint: { type: String, default: '' },
  icon: { type: [Object, Function], default: null },
  tone: { type: String, default: 'brand' },
  interactive: Boolean,
  active: Boolean,
})

const iconTone = computed(
  () =>
    ({
      brand: 'bg-brand-50 text-brand-600',
      neutral: 'bg-ink-100 text-ink-600',
      ok: 'bg-emerald-50 text-emerald-600',
      warn: 'bg-amber-50 text-amber-600',
      bad: 'bg-rose-50 text-rose-600',
      sky: 'bg-sky-50 text-sky-600',
      violet: 'bg-violet-50 text-violet-600',
    })[props.tone] || 'bg-brand-50 text-brand-600',
)
</script>
