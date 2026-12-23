<template>
  <span
    class="inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset"
    :class="look.cls"
  >
    <component :is="look.icon" class="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
    <span>{{ look.text }}</span>
  </span>
</template>

<script setup>
import { computed } from 'vue'
import IconCheck from '~icons/lucide/circle-check'
import IconAlert from '~icons/lucide/triangle-alert'
import IconX from '~icons/lucide/circle-x'

const props = defineProps({
  fit: { type: Object, required: true },
  compact: Boolean,
})

const look = computed(() => {
  const f = props.fit
  if (f.status === 'ok') {
    return {
      cls: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
      icon: IconCheck,
      text: props.compact ? `${f.free} free` : `Fits · ${f.free} free`,
    }
  }
  if (f.status === 'tight') {
    return {
      cls: 'bg-amber-50 text-amber-800 ring-amber-200',
      icon: IconAlert,
      text: props.compact ? `Extra bench · ${f.free_max} free` : `Uses extra bench · ${f.free_max} free`,
    }
  }
  return {
    cls: 'bg-rose-50 text-rose-700 ring-rose-200',
    icon: IconX,
    text: props.compact ? `Short by ${-f.free_max}` : `Over capacity · short ${-f.free_max}`,
  }
})
</script>
