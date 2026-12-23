<template>
  <component
    :is="to ? 'RouterLink' : 'div'"
    :to="to"
    class="block rounded-2xl border bg-white p-3.5 shadow-card transition sm:p-4"
    :class="[
      selected
        ? 'border-brand-500 ring-2 ring-brand-500/20'
        : live
          ? 'border-emerald-300 ring-1 ring-emerald-200'
          : 'border-ink-200/80',
      to && 'hover:border-brand-300 hover:shadow-card-hover',
    ]"
  >
    <div class="flex items-start gap-3">
      <!-- Time rail -->
      <div class="w-[4.75rem] shrink-0 border-r border-ink-100 pr-2.5 text-[13px] leading-tight">
        <p class="tabular font-semibold text-ink-900">{{ time12(item.from_time) }}</p>
        <p class="tabular mt-0.5 text-xs text-ink-500">{{ time12(item.to_time) }}</p>
        <span
          v-if="live"
          class="mt-1.5 inline-flex items-center gap-1 rounded-full bg-emerald-50 px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-emerald-700 ring-1 ring-inset ring-emerald-200"
        >
          <span class="h-1.5 w-1.5 animate-pulse rounded-full bg-emerald-500" aria-hidden="true" />
          Live
        </span>
      </div>

      <!-- Content -->
      <div class="min-w-0 flex-1">
        <div class="flex items-start justify-between gap-2">
          <div class="min-w-0 flex-1">
            <p v-if="showRoom" class="mb-1 text-2xs font-semibold uppercase tracking-wide text-ink-500">{{ item.room }}</p>
            <div class="flex flex-wrap items-center gap-1.5">
              <span
                v-for="c in item.classes"
                :key="c.standard + c.batch"
                class="rounded-lg bg-ink-100 px-2 py-0.5 text-[13px] font-semibold text-ink-900"
              >
                {{ c.standard }} · {{ c.batch }}
              </span>
            </div>
          </div>
          <RouterLink
            v-if="editTo"
            :to="editTo"
            class="grid h-8 w-8 shrink-0 place-items-center rounded-lg text-ink-400 transition hover:bg-ink-100 hover:text-brand-600"
            aria-label="Edit this class"
            @click.stop
          >
            <IconPencil class="h-4 w-4" aria-hidden="true" />
          </RouterLink>
          <IconChevronRight v-else-if="to" class="mt-0.5 h-4 w-4 shrink-0 text-ink-300" aria-hidden="true" />
        </div>

        <p class="mt-2 text-[13px] text-ink-600">
          <span class="tabular font-semibold text-ink-900">{{ item.count.total }} students</span>
          <span v-if="item.gender === 'Boys & Girls'"> · {{ item.count.boys }}B, {{ item.count.girls }}G</span>
          <span v-else> · {{ item.gender }} only</span>
        </p>

        <div class="mt-2 flex flex-wrap items-center gap-1.5">
          <span
            class="rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset"
            :class="
              item.class_type === 'Combined'
                ? 'bg-violet-50 text-violet-700 ring-violet-200'
                : 'bg-sky-50 text-sky-700 ring-sky-200'
            "
          >
            {{ item.class_type }}
          </span>
          <FitBadge :fit="item.fit" />
        </div>

        <p v-if="showDays" class="mt-2 text-xs text-ink-500">{{ dayRange(item.days) }}</p>
      </div>
    </div>
  </component>
</template>

<script setup>
import IconPencil from '~icons/lucide/pencil'
import IconChevronRight from '~icons/lucide/chevron-right'
import { dayRange, time12 } from '@/format'
import FitBadge from '@/components/FitBadge.vue'

defineProps({
  item: { type: Object, required: true },
  to: { type: Object, default: null },
  editTo: { type: Object, default: null },
  live: Boolean,
  selected: Boolean,
  showRoom: Boolean,
  showDays: Boolean,
})
</script>
