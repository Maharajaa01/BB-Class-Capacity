<template>
  <div class="space-y-5">
    <!-- Page header -->
    <div class="flex flex-wrap items-end justify-between gap-3">
      <div>
        <h1 class="page-title">Classrooms</h1>
        <p class="mt-0.5 text-[13px] text-ink-500">
          <template v-if="data">{{ DAY_NAMES[data.today] }}, {{ time12(data.now) }} · live occupancy across all rooms</template>
          <template v-else>Rooms, benches, seats and live occupancy.</template>
        </p>
      </div>
      <div class="flex items-center gap-2">
        <button
          type="button"
          class="btn-ghost !h-9 !px-3 text-[13px]"
          :disabled="loading"
          aria-label="Refresh rooms"
          @click="reload()"
        >
          <IconRefresh class="h-4 w-4 text-ink-500" :class="loading && 'animate-spin'" aria-hidden="true" />
          <span class="hidden sm:inline">Refresh</span>
        </button>
        <RouterLink v-if="data?.can_edit" :to="{ name: 'RoomNew' }" class="btn-primary hidden !h-9 !px-3.5 text-[13px] sm:inline-flex lg:hidden">
          <IconPlus class="h-4 w-4" aria-hidden="true" />
          Add room
        </RouterLink>
      </div>
    </div>

    <StudentsSource :students="data?.students" />

    <Skeleton v-if="!data && loading" :stats="4" :rows="6" grid />
    <LoadError v-else-if="!data && error" :message="error" @retry="reload" />

    <template v-else-if="data">
      <!-- Attention banner when any room has over-capacity classes -->
      <button
        v-if="problemRooms > 0 && filter !== 'problems'"
        type="button"
        class="flex w-full items-center gap-3 rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-left text-[13px] text-rose-800 transition hover:bg-rose-100/70"
        @click="filter = 'problems'"
      >
        <span class="grid h-8 w-8 shrink-0 place-items-center rounded-xl bg-rose-100 text-rose-600">
          <IconAlert class="h-4 w-4" aria-hidden="true" />
        </span>
        <span class="min-w-0 flex-1">
          <span class="font-semibold">{{ plural(totalProblems, 'class') }} exceed room capacity</span>
          <span class="block text-xs text-rose-700/80">Across {{ plural(problemRooms, 'room') }}. Tap to filter.</span>
        </span>
        <IconChevron class="h-4 w-4 shrink-0 text-rose-400" aria-hidden="true" />
      </button>

      <!-- KPI tiles -->
      <section class="grid grid-cols-2 gap-3 lg:grid-cols-4" aria-label="Totals">
        <StatTile label="Rooms in use" :value="data.totals.rooms" :icon="IconDoor" tone="brand" />
        <StatTile label="Total benches" :value="data.totals.benches" :icon="IconArmchair" tone="neutral" />
        <StatTile
          :label="data.totals.extra_seats ? `Regular seats (+${data.totals.extra_seats})` : 'Regular seats'"
          :value="data.totals.seats"
          :icon="IconUsers"
          tone="ok"
        />
        <StatTile
          label="Short · Long benches"
          :value="`${data.totals.short_benches} · ${data.totals.long_benches}`"
          :icon="IconLayout"
          tone="violet"
        />
      </section>

      <!-- Search & filter bar -->
      <div v-if="data.rooms.length" class="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between">
        <div class="inline-flex max-w-full overflow-x-auto rounded-xl bg-ink-100 p-1 no-scrollbar" role="tablist" aria-label="Filter rooms">
          <button
            v-for="f in filters"
            :key="f.value"
            type="button"
            role="tab"
            :aria-selected="filter === f.value"
            class="flex h-8 shrink-0 items-center gap-1.5 whitespace-nowrap rounded-lg px-3 text-[13px] font-medium transition"
            :class="filter === f.value ? 'bg-white text-ink-900 shadow-sm' : 'text-ink-500 hover:text-ink-800'"
            @click="filter = f.value"
          >
            {{ f.label }}
            <span
              v-if="f.count !== undefined"
              class="rounded-full px-1.5 text-2xs font-semibold tabular"
              :class="
                filter === f.value
                  ? f.value === 'problems' && f.count > 0
                    ? 'bg-rose-50 text-rose-700'
                    : 'bg-brand-50 text-brand-700'
                  : 'bg-ink-200 text-ink-600'
              "
            >
              {{ f.count }}
            </span>
          </button>
        </div>

        <div class="relative sm:w-64">
          <IconSearch class="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-400" aria-hidden="true" />
          <input
            v-model="query"
            type="search"
            class="field-input !h-10 pl-9"
            placeholder="Search room or floor…"
            aria-label="Search rooms"
          />
        </div>
      </div>

      <!-- Empty states -->
      <div v-if="!data.rooms.length" class="card">
        <StateMessage
          :icon="IconDoor"
          title="No rooms yet"
          :message="data.can_edit ? 'Add your first classroom with its short and long benches.' : 'A Class Capacity Manager has not added any rooms yet.'"
        >
          <RouterLink v-if="data.can_edit" :to="{ name: 'RoomNew' }" class="btn-primary">
            <IconPlus class="h-4 w-4" aria-hidden="true" />
            Add a room
          </RouterLink>
        </StateMessage>
      </div>

      <div v-else-if="!filteredRooms.length" class="card">
        <StateMessage :icon="IconSearchX" title="No matching rooms" message="Try a different search term or clear your filter.">
          <button type="button" class="btn-ghost" @click="filter = 'all'; query = ''">Clear filters</button>
        </StateMessage>
      </div>

      <!-- Room cards -->
      <ul v-else class="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
        <li v-for="room in filteredRooms" :key="room.name">
          <RouterLink
            :to="{ name: 'Room', params: { room: room.name } }"
            class="card group flex h-full flex-col p-4 transition hover:border-brand-300 hover:shadow-card-hover active:scale-[.99]"
            :class="!room.is_active && 'bg-ink-25 opacity-75'"
          >
            <!-- Header -->
            <div class="flex items-start gap-3">
              <span
                class="grid h-10 w-10 shrink-0 place-items-center rounded-xl transition"
                :class="
                  room.problems
                    ? 'bg-rose-50 text-rose-600'
                    : room.now
                      ? 'bg-emerald-50 text-emerald-600'
                      : 'bg-brand-50 text-brand-600'
                "
              >
                <IconDoor class="h-5 w-5" aria-hidden="true" />
              </span>
              <div class="min-w-0 flex-1">
                <div class="flex items-center gap-2">
                  <p class="truncate text-[15px] font-semibold text-ink-900 group-hover:text-brand-700">{{ room.room_name }}</p>
                  <span
                    v-if="!room.is_active"
                    class="shrink-0 rounded-full bg-ink-100 px-2 py-0.5 text-2xs font-medium text-ink-500"
                  >
                    Inactive
                  </span>
                </div>
                <p class="truncate text-xs text-ink-500">{{ room.location || 'No floor set' }}</p>
              </div>
              <IconChevron class="mt-1 h-4 w-4 shrink-0 text-ink-300 transition group-hover:translate-x-0.5 group-hover:text-brand-500" aria-hidden="true" />
            </div>

            <!-- Bench & seat stats -->
            <div class="mt-4 grid grid-cols-3 divide-x divide-ink-100 rounded-xl bg-ink-50 py-2.5 text-center">
              <div>
                <p class="tabular text-[17px] font-semibold text-ink-900">{{ room.total_benches }}</p>
                <p class="text-2xs text-ink-500">benches</p>
              </div>
              <div>
                <p class="tabular text-[17px] font-semibold text-ink-900">
                  {{ room.seats }}<span v-if="room.extra_seats" class="text-xs font-medium text-brand-600">+{{ room.extra_seats }}</span>
                </p>
                <p class="text-2xs text-ink-500">seats</p>
              </div>
              <div>
                <p class="tabular text-[15px] font-semibold leading-6 text-ink-700">{{ room.short_benches }} · {{ room.long_benches }}</p>
                <p class="text-2xs text-ink-500">short · long</p>
              </div>
            </div>

            <!-- Live occupancy bar -->
            <div v-if="room.now" class="mt-3.5 space-y-1.5">
              <div class="flex items-center justify-between gap-2 text-xs">
                <span class="inline-flex min-w-0 items-center gap-1.5 font-medium text-emerald-700">
                  <span class="h-1.5 w-1.5 shrink-0 animate-pulse rounded-full bg-emerald-500" aria-hidden="true" />
                  <span class="truncate">{{ room.now.title }}</span>
                </span>
                <span class="tabular shrink-0 font-semibold text-ink-700">{{ room.now.count.total }} / {{ room.seats }}</span>
              </div>
              <div class="h-1.5 overflow-hidden rounded-full bg-ink-100">
                <div
                  class="h-full rounded-full transition-all"
                  :class="fillBarClass(room)"
                  :style="{ width: `${Math.min(100, Math.round((room.now.count.total / Math.max(room.seats, 1)) * 100))}%` }"
                />
              </div>
              <p class="text-2xs text-ink-500">In use until {{ time12(room.now.to_time) }}</p>
            </div>

            <div v-else class="mt-3.5 flex-1 text-xs text-ink-500">
              <p v-if="room.next" class="flex items-center gap-1.5">
                <span class="h-1.5 w-1.5 shrink-0 rounded-full bg-ink-300" aria-hidden="true" />
                <span>Free now · next <b class="font-medium text-ink-700">{{ time12(room.next.from_time) }}</b> ({{ room.next.title }})</span>
              </p>
              <p v-else class="flex items-center gap-1.5">
                <span class="h-1.5 w-1.5 shrink-0 rounded-full bg-ink-300" aria-hidden="true" />
                {{ room.today.length ? 'Free for the rest of today' : 'No classes scheduled today' }}
              </p>
            </div>

            <!-- Footer chips -->
            <div class="mt-3.5 flex flex-wrap items-center gap-1.5 border-t border-ink-100 pt-3 text-xs">
              <span class="rounded-full bg-ink-100 px-2.5 py-0.5 font-medium text-ink-600">
                {{ room.today.length ? plural(room.today.length, 'class', 'classes') + ' today' : '0 classes today' }}
              </span>
              <span
                v-if="room.problems"
                class="inline-flex items-center gap-1 rounded-full bg-rose-50 px-2.5 py-0.5 font-medium text-rose-700 ring-1 ring-inset ring-rose-200"
              >
                <IconAlert class="h-3 w-3" aria-hidden="true" />
                {{ plural(room.problems, 'issue') }}
              </span>
            </div>
          </RouterLink>
        </li>
      </ul>

      <InstallApp />
    </template>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import IconAlert from '~icons/lucide/triangle-alert'
import IconArmchair from '~icons/lucide/armchair'
import IconChevron from '~icons/lucide/chevron-right'
import IconDoor from '~icons/lucide/door-open'
import IconLayout from '~icons/lucide/layout-grid'
import IconPlus from '~icons/lucide/plus'
import IconRefresh from '~icons/lucide/refresh-cw'
import IconSearch from '~icons/lucide/search'
import IconSearchX from '~icons/lucide/search-x'
import IconUsers from '~icons/lucide/users'
import { useLoad } from '@/composables/useLoad'
import { DAY_NAMES, plural, time12 } from '@/format'
import InstallApp from '@/components/InstallApp.vue'
import LoadError from '@/components/LoadError.vue'
import Skeleton from '@/components/Skeleton.vue'
import StateMessage from '@/components/StateMessage.vue'
import StatTile from '@/components/StatTile.vue'
import StudentsSource from '@/components/StudentsSource.vue'

const { data, loading, error, reload } = useLoad('bb_classcapacity.api.get_rooms')

const query = ref('')
const filter = ref('all')

const totalProblems = computed(() => (data.value?.rooms || []).reduce((n, r) => n + (r.problems || 0), 0))
const problemRooms = computed(() => (data.value?.rooms || []).filter((r) => r.problems > 0).length)
const busyCount = computed(() => (data.value?.rooms || []).filter((r) => r.now).length)
const freeCount = computed(() => (data.value?.rooms || []).filter((r) => r.is_active && !r.now).length)

const filters = computed(() => [
  { value: 'all', label: 'All', count: data.value?.rooms.length || 0 },
  { value: 'busy', label: 'In use', count: busyCount.value },
  { value: 'free', label: 'Free', count: freeCount.value },
  { value: 'problems', label: 'Issues', count: problemRooms.value },
])

const filteredRooms = computed(() => {
  const rooms = data.value?.rooms || []
  const q = query.value.trim().toLowerCase()
  return rooms.filter((r) => {
    if (filter.value === 'busy' && !r.now) return false
    if (filter.value === 'free' && (!r.is_active || r.now)) return false
    if (filter.value === 'problems' && !r.problems) return false
    if (q) {
      const hay = `${r.room_name} ${r.location || ''}`.toLowerCase()
      return hay.includes(q)
    }
    return true
  })
})

function fillBarClass(room) {
  const total = room.now.count.total
  if (total > room.seats + (room.extra_seats || 0)) return 'bg-rose-500'
  if (total > room.seats) return 'bg-amber-500'
  return 'bg-emerald-500'
}
</script>
