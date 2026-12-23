<template>
  <div class="space-y-5">
    <!-- Page header -->
    <div class="flex flex-wrap items-end justify-between gap-3">
      <div>
        <h1 class="page-title">Timetable</h1>
        <p class="mt-0.5 text-[13px] text-ink-500">
          <template v-if="data">
            {{ DAY_NAMES[data.day] }}<span v-if="isToday"> (today)</span> · {{ plural(totalSlots, 'class', 'classes') }} in {{ plural(data.rooms.length, 'room') }}
          </template>
          <template v-else>Which class sits in which room, day by day.</template>
        </p>
      </div>
      <button
        type="button"
        class="btn-ghost !h-9 !px-3 text-[13px]"
        :disabled="loading"
        aria-label="Refresh timetable"
        @click="reload()"
      >
        <IconRefresh class="h-4 w-4 text-ink-500" :class="loading && 'animate-spin'" aria-hidden="true" />
        <span class="hidden sm:inline">Refresh</span>
      </button>
    </div>

    <StudentsSource :students="data?.students" />

    <!-- Day selector + search -->
    <div class="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between">
      <div class="grid grid-cols-7 gap-1 rounded-xl bg-ink-100 p-1 sm:inline-flex" role="tablist" aria-label="Day">
        <button
          v-for="d in DAYS"
          :key="d"
          type="button"
          role="tab"
          :aria-selected="day === d"
          class="rounded-lg px-2 py-1.5 text-center text-[13px] font-medium transition sm:px-3.5"
          :class="day === d ? 'bg-white text-ink-900 shadow-sm' : 'text-ink-500 hover:text-ink-800'"
          @click="day = d"
        >
          {{ d }}
        </button>
      </div>

      <div class="flex items-center gap-2">
        <button
          type="button"
          class="btn-ghost !h-10 shrink-0 !px-3 text-[13px]"
          :class="onlyBusy && '!border-brand-500 !bg-brand-50 !text-brand-700'"
          :aria-pressed="onlyBusy"
          @click="onlyBusy = !onlyBusy"
        >
          Scheduled only
        </button>
        <div class="relative flex-1 sm:w-56">
          <IconSearch class="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-400" aria-hidden="true" />
          <input v-model="query" type="search" class="field-input !h-10 pl-9" placeholder="Filter rooms…" aria-label="Filter rooms" />
        </div>
      </div>
    </div>

    <Skeleton v-if="!data && loading" :rows="4" grid />
    <LoadError v-else-if="!data && error" :message="error" @retry="reload" />

    <template v-else-if="data">
      <div v-if="!data.rooms.length" class="card">
        <StateMessage :icon="IconDoor" title="No rooms yet" message="Add rooms on the Classrooms page first." />
      </div>

      <div v-else-if="!filteredRooms.length" class="card">
        <StateMessage :icon="IconSearchX" title="No matching rooms" message="No rooms match your filter for this day.">
          <button type="button" class="btn-ghost" @click="query = ''; onlyBusy = false">Clear filters</button>
        </StateMessage>
      </div>

      <div v-else class="grid gap-4 md:grid-cols-2" :class="loading && 'opacity-70'">
        <section v-for="room in filteredRooms" :key="room.name" class="card flex flex-col p-4">
          <div class="flex items-center justify-between gap-2 border-b border-ink-100 pb-3">
            <RouterLink :to="{ name: 'Room', params: { room: room.name } }" class="group flex min-w-0 flex-1 items-center gap-2.5">
              <span class="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-50 text-brand-600">
                <IconDoor class="h-4 w-4" aria-hidden="true" />
              </span>
              <span class="min-w-0 flex-1">
                <span class="block truncate text-[15px] font-semibold text-ink-900 group-hover:text-brand-700">{{ room.room_name }}</span>
                <span class="tabular block text-2xs text-ink-500">
                  {{ room.total_benches }} benches · {{ room.seats }}<template v-if="room.extra_seats">+{{ room.extra_seats }}</template> seats
                </span>
              </span>
            </RouterLink>
            <RouterLink
              v-if="session.canEdit()"
              :to="{ name: 'SlotNew', params: { room: room.name }, query: { day } }"
              class="grid h-8 w-8 shrink-0 place-items-center rounded-lg text-ink-400 transition hover:bg-brand-50 hover:text-brand-600"
              :aria-label="`Add class to ${room.room_name}`"
            >
              <IconPlus class="h-4 w-4" aria-hidden="true" />
            </RouterLink>
          </div>

          <div v-if="!room.slots.length" class="mt-3 rounded-xl bg-ink-50 px-3 py-6 text-center text-xs text-ink-500">
            Free all {{ DAY_NAMES[data.day] }}
          </div>

          <ul v-else class="mt-3 space-y-2.5">
            <li v-for="s in room.slots" :key="s.name">
              <SlotCard
                :item="s"
                :live="isToday && s.from_time <= data.now && data.now < s.to_time"
                :to="{ name: 'Room', params: { room: room.name } }"
                :edit-to="session.canEdit() ? { name: 'SlotEdit', params: { room: room.name, slotId: s.name } } : null"
              />
            </li>
          </ul>
        </section>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import IconDoor from '~icons/lucide/door-open'
import IconPlus from '~icons/lucide/plus'
import IconRefresh from '~icons/lucide/refresh-cw'
import IconSearch from '~icons/lucide/search'
import IconSearchX from '~icons/lucide/search-x'
import { useLoad } from '@/composables/useLoad'
import { DAY_NAMES, DAYS, plural } from '@/format'
import { session } from '@/session'
import LoadError from '@/components/LoadError.vue'
import Skeleton from '@/components/Skeleton.vue'
import SlotCard from '@/components/SlotCard.vue'
import StateMessage from '@/components/StateMessage.vue'
import StudentsSource from '@/components/StudentsSource.vue'

const day = ref(DAYS[(new Date().getDay() + 6) % 7])
const query = ref('')
const onlyBusy = ref(false)

const { data, loading, error, reload } = useLoad('bb_classcapacity.api.get_timetable', () => ({ day: day.value }), day)

const isToday = computed(() => data.value?.day === data.value?.today)
const totalSlots = computed(() => data.value.rooms.reduce((n, r) => n + r.slots.length, 0))

const filteredRooms = computed(() => {
  const rooms = data.value?.rooms || []
  const q = query.value.trim().toLowerCase()
  return rooms.filter((r) => {
    if (onlyBusy.value && !r.slots.length) return false
    if (q) {
      const hay = `${r.room_name} ${r.slots.map((s) => s.title).join(' ')}`.toLowerCase()
      return hay.includes(q)
    }
    return true
  })
})
</script>
