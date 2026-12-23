<template>
  <div>
    <div class="flex flex-wrap gap-1.5">
      <button
        v-for="d in DAYS"
        :key="d"
        type="button"
        class="chip min-w-[3.25rem] justify-center !px-2.5"
        :class="model.includes(d) && 'chip-on'"
        :aria-pressed="model.includes(d)"
        @click="toggle(d)"
      >
        {{ d }}
      </button>
    </div>
    <div class="mt-2.5 flex flex-wrap gap-x-3.5 gap-y-1 text-xs font-medium">
      <button type="button" class="text-brand-600 hover:text-brand-700 hover:underline" @click="model = DAYS.slice(0, 6)">Mon – Sat</button>
      <button type="button" class="text-brand-600 hover:text-brand-700 hover:underline" @click="model = DAYS.slice(0, 5)">Mon – Fri</button>
      <button type="button" class="text-brand-600 hover:text-brand-700 hover:underline" @click="model = ['Sat', 'Sun']">Weekend</button>
      <button type="button" class="text-brand-600 hover:text-brand-700 hover:underline" @click="model = [...DAYS]">Every day</button>
    </div>
  </div>
</template>

<script setup>
import { DAYS } from '@/format'

const model = defineModel({ type: Array, required: true })

function toggle(day) {
  const next = model.value.includes(day) ? model.value.filter((d) => d !== day) : [...model.value, day]
  model.value = DAYS.filter((d) => next.includes(d))
}
</script>
