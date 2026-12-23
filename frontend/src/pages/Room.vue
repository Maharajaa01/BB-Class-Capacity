<template>
  <div class="space-y-5">
    <!-- Breadcrumb & Header (desktop) -->
    <div class="hidden items-end justify-between gap-4 lg:flex">
      <div>
        <RouterLink
          :to="{ name: 'Rooms' }"
          class="inline-flex items-center gap-1 text-[13px] font-medium text-ink-500 transition hover:text-ink-900"
        >
          <IconArrowLeft class="h-3.5 w-3.5" aria-hidden="true" />
          Classrooms
        </RouterLink>
        <div class="mt-1 flex items-center gap-2.5">
          <h1 class="page-title">{{ data?.room.room_name || room }}</h1>
          <span
            v-if="data && !data.room.is_active"
            class="rounded-full bg-ink-100 px-2.5 py-0.5 text-xs font-medium text-ink-500"
          >
            Inactive
          </span>
        </div>
        <p v-if="data" class="mt-0.5 text-[13px] text-ink-500">
          {{ data.room.location || 'No floor set' }} · {{ benchSummary(data.room) }}
        </p>
      </div>
      <div v-if="data?.can_edit" class="flex items-center gap-2">
        <RouterLink :to="{ name: 'RoomEdit', params: { room: data.room.name } }" class="btn-ghost !h-9 text-[13px]">
          <IconPencil class="h-4 w-4 text-ink-500" aria-hidden="true" />
          Edit room
        </RouterLink>
        <RouterLink
          v-if="data.room.is_active"
          :to="{ name: 'SlotNew', params: { room: data.room.name }, query: { day } }"
          class="btn-primary !h-9 text-[13px]"
        >
          <IconPlus class="h-4 w-4" aria-hidden="true" />
          Add class
        </RouterLink>
      </div>
    </div>

    <StudentsSource :students="data?.students" />

    <Skeleton v-if="!data && loading" :rows="3" />
    <LoadError v-else-if="!data && error" :message="error" @retry="reload" />

    <div v-else-if="data" class="grid grid-cols-1 gap-5 lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)] lg:items-start">
      <!-- Capacity & Seating layout -->
      <section class="card min-w-0 space-y-4 p-4 sm:p-5">
        <div class="flex items-start justify-between gap-3">
          <div>
            <p class="section-title">Room capacity</p>
            <p class="mt-1 flex items-baseline gap-1.5 text-ink-900">
              <span class="tabular text-3xl font-semibold tracking-tight">{{ roomData.seats }}</span>
              <span class="text-sm font-medium text-ink-500">regular seats</span>
              <span v-if="roomData.extra_seats" class="tabular text-sm font-semibold text-brand-600">+{{ roomData.extra_seats }} extra</span>
            </p>
            <p class="mt-0.5 text-xs text-ink-500">{{ seatMath }} · {{ roomData.total_benches }} benches total</p>
          </div>
          <RouterLink
            v-if="data.can_edit"
            :to="{ name: 'RoomEdit', params: { room: roomData.name } }"
            class="btn-ghost !h-8 !px-2.5 text-xs lg:hidden"
          >
            <IconPencil class="h-3.5 w-3.5" aria-hidden="true" />
            Edit
          </RouterLink>
        </div>

        <!-- Occupancy progress bar for selected class -->
        <div v-if="selectedSlot" class="rounded-xl border border-ink-100 bg-ink-50 p-3">
          <div class="flex items-center justify-between gap-2 text-xs">
            <span class="truncate font-medium text-ink-800">{{ selectedSlot.title }}</span>
            <span class="tabular shrink-0 font-semibold" :class="fillTone.text">
              {{ selectedSlot.count.total }} / {{ roomData.seats }} seats ({{ fillPct }}%)
            </span>
          </div>
          <div class="mt-2 h-2 overflow-hidden rounded-full bg-ink-200/70">
            <div class="h-full rounded-full transition-all" :class="fillTone.bar" :style="{ width: `${Math.min(100, fillPct)}%` }" />
          </div>
          <p v-if="selectedSlot.count.total > roomData.max_seats" class="mt-2 text-xs font-semibold text-rose-700">
            {{ selectedSlot.count.total - roomData.max_seats }} students would have no seat.
          </p>
          <p v-else-if="selectedSlot.count.total > roomData.seats" class="mt-2 text-xs font-semibold text-amber-800">
            Extra bench needed for {{ selectedSlot.count.total - roomData.seats }} students.
          </p>
        </div>

        <div v-if="roomData.total_benches">
          <p class="section-title mb-2">Seating layout</p>
          <BenchMap
            :short-benches="roomData.short_benches"
            :long-benches="roomData.long_benches"
            :extra-benches="roomData.extra_benches"
            :filled="selectedSlot?.count.total || 0"
          />
          <p v-if="daySlots.length > 1" class="mt-2 text-xs text-ink-400">
            Tap any class <span class="lg:hidden">below</span><span class="hidden lg:inline">on the right</span> to preview it on the benches.
          </p>
        </div>

        <p v-if="roomData.notes" class="whitespace-pre-line rounded-xl bg-ink-50 px-3.5 py-2.5 text-[13px] text-ink-600">
          {{ roomData.notes }}
        </p>
      </section>

      <!-- Schedule by day -->
      <section class="min-w-0 space-y-3.5">
        <div class="flex items-center justify-between gap-3">
          <div>
            <h2 class="text-[15px] font-semibold text-ink-900">Who uses this room</h2>
            <p class="text-xs text-ink-500">
              {{ DAY_NAMES[day] }}<span v-if="day === data.today"> (today)</span> · {{ plural(daySlots.length, 'class', 'classes') }}
            </p>
          </div>
          <RouterLink
            v-if="data.can_edit && roomData.is_active"
            :to="{ name: 'SlotNew', params: { room: roomData.name }, query: { day } }"
            class="btn-primary !h-9 !px-3.5 text-[13px] lg:hidden"
          >
            <IconPlus class="h-4 w-4" aria-hidden="true" />
            Add class
          </RouterLink>
        </div>

        <!-- Clean day selector strip -->
        <div class="grid grid-cols-7 gap-1 rounded-xl bg-ink-100 p-1" role="tablist" aria-label="Day">
          <button
            v-for="d in DAYS"
            :key="d"
            type="button"
            role="tab"
            :aria-selected="day === d"
            class="flex flex-col items-center justify-center rounded-lg py-1.5 text-center transition"
            :class="day === d ? 'bg-white text-ink-900 shadow-sm' : 'text-ink-500 hover:text-ink-800'"
            @click="day = d"
          >
            <span class="text-xs font-medium">{{ d }}</span>
            <span
              class="tabular mt-0.5 text-2xs font-semibold leading-none"
              :class="day === d ? 'text-brand-600' : countFor(d) ? 'text-ink-700' : 'text-ink-400'"
            >
              {{ countFor(d) || '–' }}
            </span>
          </button>
        </div>

        <div v-if="!daySlots.length" class="card">
          <StateMessage
            :icon="IconCalendar"
            :title="`Free all ${DAY_NAMES[day]}`"
            :message="data.can_edit ? 'Add a class to schedule which students use this room.' : 'No classes are scheduled in this room on this day.'"
          >
            <RouterLink
              v-if="data.can_edit && roomData.is_active"
              :to="{ name: 'SlotNew', params: { room: roomData.name }, query: { day } }"
              class="btn-primary !h-9 text-[13px]"
            >
              <IconPlus class="h-4 w-4" aria-hidden="true" />
              Add class
            </RouterLink>
          </StateMessage>
        </div>

        <ul v-else class="space-y-2.5">
          <li v-for="s in daySlots" :key="s.name">
            <div role="button" tabindex="0" class="cursor-pointer focus:outline-none" @click="selected = s.name" @keydown.enter="selected = s.name">
              <SlotCard
                :item="s"
                :live="isLive(s)"
                :selected="selectedSlot?.name === s.name"
                :edit-to="data.can_edit ? { name: 'SlotEdit', params: { room: roomData.name, slotId: s.name } } : null"
                show-days
              />
            </div>
          </li>
        </ul>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import IconArrowLeft from '~icons/lucide/arrow-left'
import IconCalendar from '~icons/lucide/calendar-x'
import IconPencil from '~icons/lucide/pencil'
import IconPlus from '~icons/lucide/plus'
import { useLoad } from '@/composables/useLoad'
import { setPageTitle } from '@/composables/usePageTitle'
import { benchSummary, DAY_NAMES, DAYS, plural } from '@/format'
import BenchMap from '@/components/BenchMap.vue'
import LoadError from '@/components/LoadError.vue'
import Skeleton from '@/components/Skeleton.vue'
import SlotCard from '@/components/SlotCard.vue'
import StateMessage from '@/components/StateMessage.vue'
import StudentsSource from '@/components/StudentsSource.vue'

const props = defineProps({ room: { type: String, required: true } })

const { data, loading, error, reload } = useLoad('bb_classcapacity.api.get_room', () => ({ name: props.room }), () => props.room)

const roomData = computed(() => data.value.room)
const seatMath = computed(() => {
  const r = roomData.value
  const parts = []
  if (r.short_benches) parts.push(`${r.short_benches} short × 2`)
  if (r.long_benches) parts.push(`${r.long_benches} long × 3`)
  return parts.join(' + ') || 'No benches yet'
})

const day = ref(null)
const selected = ref(null)

watch(
  data,
  (d) => {
    if (!d) return
    setPageTitle(d.room.room_name)
    if (!day.value) day.value = d.today
  },
  { immediate: true },
)

const slotsOn = (d) => (data.value?.slots || []).filter((s) => s.days.includes(d))
const countFor = (d) => slotsOn(d).length
const daySlots = computed(() => (day.value ? slotsOn(day.value) : []))
const isLive = (s) => day.value === data.value.today && s.from_time <= data.value.now && data.value.now < s.to_time

const selectedSlot = computed(
  () => daySlots.value.find((s) => s.name === selected.value) || daySlots.value.find(isLive) || daySlots.value[0] || null,
)
watch(day, () => (selected.value = null))

const fillPct = computed(() => {
  if (!selectedSlot.value || !roomData.value.seats) return 0
  return Math.round((selectedSlot.value.count.total / roomData.value.seats) * 100)
})
const fillTone = computed(() => {
  const n = selectedSlot.value?.count.total || 0
  if (n > roomData.value.max_seats) return { bar: 'bg-rose-500', text: 'text-rose-700' }
  if (n > roomData.value.seats) return { bar: 'bg-amber-500', text: 'text-amber-700' }
  return { bar: 'bg-brand-600', text: 'text-ink-900' }
})
</script>
