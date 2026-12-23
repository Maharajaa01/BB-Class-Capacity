<template>
  <div class="space-y-5">
    <!-- Page header -->
    <div class="flex flex-wrap items-end justify-between gap-3">
      <div>
        <h1 class="page-title">Students</h1>
        <p class="mt-0.5 text-[13px] text-ink-500">
          <template v-if="data">From tuition site · updated {{ ago(data.students.fetched_at) }}</template>
          <template v-else>Active students by standard, batch, boys and girls.</template>
        </p>
      </div>
      <button
        type="button"
        class="btn-ghost !h-9 !px-3 text-[13px]"
        :disabled="loading"
        @click="reload({ refresh: 1 })"
      >
        <IconRefresh class="h-4 w-4 text-ink-500" :class="loading && 'animate-spin'" aria-hidden="true" />
        Refresh
      </button>
    </div>

    <StudentsSource :students="data?.students" />

    <Skeleton v-if="!data && loading" :stats="4" :rows="4" grid />
    <LoadError v-else-if="!data && error" :message="error" @retry="reload" />

    <template v-else-if="data">
      <!-- KPI tiles -->
      <section class="grid grid-cols-2 gap-3 lg:grid-cols-4" aria-label="Totals">
        <StatTile label="Active students" :value="totals.total" :icon="IconUsers" tone="brand" />
        <StatTile label="Boys" :value="totals.boys" :icon="IconUser" tone="sky" />
        <StatTile label="Girls" :value="totals.girls" :icon="IconUserRound" tone="bad" />
        <StatTile
          label="Batches with no room"
          :value="data.not_allocated"
          :icon="data.not_allocated ? IconAlert : IconCheck"
          :tone="data.not_allocated ? 'warn' : 'ok'"
          interactive
          :active="onlyUnallocated"
          :hint="data.not_allocated ? 'Tap to filter' : 'All assigned'"
          @click="onlyUnallocated = !onlyUnallocated"
        />
      </section>

      <!-- Search & filter -->
      <div v-if="data.standards.length" class="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between">
        <div class="inline-flex rounded-xl bg-ink-100 p-1" role="tablist" aria-label="Filter batches">
          <button
            type="button"
            role="tab"
            :aria-selected="!onlyUnallocated"
            class="h-8 rounded-lg px-3 text-[13px] font-medium transition"
            :class="!onlyUnallocated ? 'bg-white text-ink-900 shadow-sm' : 'text-ink-500 hover:text-ink-800'"
            @click="onlyUnallocated = false"
          >
            All standards
          </button>
          <button
            type="button"
            role="tab"
            :aria-selected="onlyUnallocated"
            class="flex h-8 items-center gap-1.5 rounded-lg px-3 text-[13px] font-medium transition"
            :class="onlyUnallocated ? 'bg-white text-ink-900 shadow-sm' : 'text-ink-500 hover:text-ink-800'"
            @click="onlyUnallocated = true"
          >
            No room yet
            <span
              class="tabular rounded-full px-1.5 text-2xs font-semibold"
              :class="onlyUnallocated ? 'bg-amber-50 text-amber-800' : 'bg-ink-200 text-ink-600'"
            >
              {{ data.not_allocated }}
            </span>
          </button>
        </div>

        <div class="relative sm:w-64">
          <IconSearch class="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-400" aria-hidden="true" />
          <input v-model="query" type="search" class="field-input !h-10 pl-9" placeholder="Search standard or batch…" aria-label="Search students" />
        </div>
      </div>

      <div v-if="!data.standards.length" class="card">
        <StateMessage
          :icon="IconUsers"
          title="No student counts"
          message="Once the tuition site can be read, students appear here by standard and batch."
        />
      </div>

      <div v-else-if="!filteredStandards.length" class="card">
        <StateMessage :icon="IconSearchX" title="No matching batches" message="Try clearing your search or filter.">
          <button type="button" class="btn-ghost" @click="query = ''; onlyUnallocated = false">Clear filters</button>
        </StateMessage>
      </div>

      <div v-else class="grid gap-4 md:grid-cols-2">
        <section v-for="s in filteredStandards" :key="s.standard" class="card overflow-hidden">
          <header class="border-b border-ink-100 bg-ink-25 px-4 py-3">
            <div class="flex items-baseline justify-between gap-2">
              <h2 class="text-[15px] font-semibold text-ink-900">{{ s.standard }}</h2>
              <span class="tabular text-xs text-ink-500">
                <b class="font-semibold text-ink-900">{{ s.total }}</b> total · {{ s.boys }}B · {{ s.girls }}G
              </span>
            </div>
            <!-- Subtle boys / girls ratio bar -->
            <div v-if="s.total > 0" class="mt-2 flex h-1.5 overflow-hidden rounded-full bg-ink-100" aria-hidden="true">
              <div class="bg-sky-500" :style="{ width: `${Math.round((s.boys / s.total) * 100)}%` }" />
              <div class="bg-rose-400" :style="{ width: `${Math.round((s.girls / s.total) * 100)}%` }" />
            </div>
          </header>

          <ul class="divide-y divide-ink-100">
            <li v-for="b in s.batches" :key="b.batch" class="space-y-2 px-4 py-3">
              <div class="flex items-center justify-between gap-3">
                <span class="text-[13px] font-semibold text-ink-900">Batch {{ b.batch }}</span>
                <span class="tabular text-xs text-ink-500">
                  <b class="font-semibold text-ink-800">{{ b.total }}</b> {{ b.total === 1 ? 'student' : 'students' }} · {{ b.boys }}B · {{ b.girls }}G
                </span>
              </div>
              <div class="flex flex-wrap gap-1.5">
                <RouterLink
                  v-for="u in b.slots"
                  :key="u.name"
                  :to="{ name: 'Room', params: { room: u.room } }"
                  class="rounded-full bg-brand-50 px-2.5 py-0.5 text-xs font-medium text-brand-700 ring-1 ring-inset ring-brand-200/80 transition hover:bg-brand-100"
                >
                  {{ u.room }} · {{ dayRange(u.days) }} {{ time12(u.from_time) }}<span v-if="u.gender !== 'Boys & Girls'"> · {{ u.gender }}</span>
                </RouterLink>
                <span
                  v-if="!b.slots.length"
                  class="rounded-full bg-amber-50 px-2.5 py-0.5 text-xs font-medium text-amber-800 ring-1 ring-inset ring-amber-200"
                >
                  No room yet
                </span>
              </div>
            </li>
          </ul>
        </section>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import IconAlert from '~icons/lucide/triangle-alert'
import IconCheck from '~icons/lucide/circle-check'
import IconRefresh from '~icons/lucide/refresh-cw'
import IconSearch from '~icons/lucide/search'
import IconSearchX from '~icons/lucide/search-x'
import IconUser from '~icons/lucide/user'
import IconUserRound from '~icons/lucide/user-round'
import IconUsers from '~icons/lucide/users'
import { useLoad } from '@/composables/useLoad'
import { ago, dayRange, time12 } from '@/format'
import LoadError from '@/components/LoadError.vue'
import Skeleton from '@/components/Skeleton.vue'
import StateMessage from '@/components/StateMessage.vue'
import StatTile from '@/components/StatTile.vue'
import StudentsSource from '@/components/StudentsSource.vue'

const { data, loading, error, reload } = useLoad('bb_classcapacity.api.get_classes')

const query = ref('')
const onlyUnallocated = ref(false)

const totals = computed(() =>
  data.value.standards.reduce(
    (t, s) => ({ total: t.total + s.total, boys: t.boys + s.boys, girls: t.girls + s.girls }),
    { total: 0, boys: 0, girls: 0 },
  ),
)

const filteredStandards = computed(() => {
  const q = query.value.trim().toLowerCase()
  return (data.value?.standards || [])
    .map((s) => {
      const batches = s.batches.filter((b) => {
        if (onlyUnallocated.value && b.slots.length) return false
        if (q) return `${s.standard} Batch ${b.batch}`.toLowerCase().includes(q)
        return true
      })
      return batches.length ? { ...s, batches } : null
    })
    .filter(Boolean)
})
</script>
