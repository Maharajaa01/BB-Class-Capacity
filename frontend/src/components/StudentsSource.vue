<template>
  <div
    v-if="students?.error"
    role="status"
    class="flex items-start gap-2.5 rounded-2xl border border-amber-200 bg-amber-50 px-4 py-3 text-[13px] text-amber-900"
  >
    <IconAlert class="mt-0.5 h-4 w-4 shrink-0 text-amber-600" aria-hidden="true" />
    <span class="min-w-0 flex-1">
      <span class="font-medium">{{ students.error }}</span>
      <span v-if="students.fetched_at" class="mt-0.5 block text-xs text-amber-800/80">Counts last read {{ ago(students.fetched_at) }}.</span>
      <span v-else class="mt-0.5 block text-xs text-amber-800/80">Student counts show as 0 until this is fixed.</span>
    </span>
  </div>
</template>

<script setup>
import IconAlert from '~icons/lucide/triangle-alert'
import { ago } from '@/format'

defineProps({ students: { type: Object, default: null } })
</script>
