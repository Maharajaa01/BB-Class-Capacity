<template>
  <div class="space-y-5 pb-28 lg:pb-0">
    <!-- Desktop header -->
    <div class="hidden items-end justify-between gap-4 lg:flex">
      <div>
        <RouterLink
          :to="{ name: 'Room', params: { room } }"
          class="inline-flex items-center gap-1 text-[13px] font-medium text-ink-500 transition hover:text-ink-900"
        >
          <IconArrowLeft class="h-3.5 w-3.5" aria-hidden="true" />
          {{ roomName || room }}
        </RouterLink>
        <h1 class="page-title mt-1">{{ slotId ? 'Edit class' : 'Add a class' }}</h1>
        <p class="mt-0.5 text-[13px] text-ink-500">Pick students and schedule; seat fit updates live on the right.</p>
      </div>
    </div>

    <Skeleton v-if="!ready && !loadError" :rows="3" />
    <LoadError v-else-if="loadError" :message="loadError" @retry="load" />

    <form v-else class="grid grid-cols-1 gap-5 lg:grid-cols-[minmax(0,1.25fr)_minmax(0,0.85fr)] lg:items-start" novalidate @submit.prevent="save">
      <div class="space-y-4">
        <StudentsSource :students="options.students" />
        <FormError :message="error" />

        <!-- 1. Students -->
        <section class="card space-y-4 p-4 sm:p-5">
          <div class="flex items-center gap-2.5">
            <span class="grid h-6 w-6 place-items-center rounded-full bg-brand-600 text-xs font-semibold text-white">1</span>
            <h2 class="text-[15px] font-semibold text-ink-900">Which students?</h2>
          </div>

          <Segmented
            v-model="form.class_type"
            :options="[
              { value: 'Individual', label: 'Individual', hint: 'One standard & batch' },
              { value: 'Combined', label: 'Combined', hint: 'Two or more together' },
            ]"
          />

          <div>
            <p class="section-title mb-2">Standard</p>
            <div class="flex flex-wrap gap-1.5">
              <button
                v-for="s in options.standards"
                :key="s.standard"
                type="button"
                class="chip"
                :class="openStandard === s.standard && 'chip-on'"
                @click="openStandard = s.standard"
              >
                {{ s.standard }}
                <span
                  v-if="pickedIn(s.standard)"
                  class="grid h-4 min-w-[16px] place-items-center rounded-full px-1 text-[10px] font-bold"
                  :class="openStandard === s.standard ? 'bg-white text-brand-700' : 'bg-brand-100 text-brand-700'"
                >
                  {{ pickedIn(s.standard) }}
                </span>
              </button>
            </div>
            <p v-if="!options.standards.length" class="text-[13px] text-ink-500">No student counts available yet.</p>
          </div>

          <div v-if="openGroup">
            <p class="section-title mb-2">
              Batch in {{ openGroup.standard }}
              <span class="font-normal normal-case tracking-normal text-ink-400">
                — {{ form.class_type === 'Combined' ? 'select all sitting together' : 'select one' }}
              </span>
            </p>
            <div class="grid grid-cols-2 gap-2 sm:grid-cols-3">
              <button
                v-for="b in openGroup.batches"
                :key="b.batch"
                type="button"
                class="rounded-xl border p-3 text-left transition active:scale-[.98]"
                :class="
                  isPicked(b)
                    ? 'border-brand-500 bg-brand-50 ring-2 ring-brand-500/20'
                    : 'border-ink-200 bg-white hover:border-ink-300 hover:bg-ink-50'
                "
                :aria-pressed="isPicked(b)"
                @click="pick(b)"
              >
                <span class="flex items-center justify-between">
                  <span class="text-[13px] font-semibold text-ink-900">Batch {{ b.batch }}</span>
                  <IconCheck v-if="isPicked(b)" class="h-4 w-4 text-brand-600" aria-hidden="true" />
                </span>
                <span class="tabular mt-0.5 block text-xs font-medium text-ink-700">{{ b.total }} students</span>
                <span class="tabular block text-2xs text-ink-500">{{ b.boys }}B · {{ b.girls }}G</span>
              </button>
            </div>
          </div>

          <div v-if="form.classes.length" class="rounded-xl bg-ink-50 p-3">
            <p class="section-title mb-1.5">Selected batches</p>
            <div class="flex flex-wrap gap-1.5">
              <span
                v-for="c in form.classes"
                :key="c.standard + c.batch"
                class="inline-flex items-center gap-1 rounded-full border border-ink-200 bg-white py-0.5 pl-3 pr-1 text-xs font-semibold text-ink-900"
              >
                {{ c.standard }} · {{ c.batch }}
                <button
                  type="button"
                  class="grid h-6 w-6 place-items-center rounded-full text-ink-400 transition hover:bg-ink-100 hover:text-ink-800"
                  :aria-label="`Remove ${c.standard} ${c.batch}`"
                  @click="unpick(c)"
                >
                  <IconX class="h-3.5 w-3.5" aria-hidden="true" />
                </button>
              </span>
            </div>
          </div>

          <div>
            <p class="section-title mb-2">Attendance group</p>
            <Segmented
              v-model="form.gender"
              :options="[
                { value: 'Boys & Girls', label: 'Both', hint: `${base.boys + base.girls}` },
                { value: 'Boys', label: 'Boys only', hint: `${base.boys}` },
                { value: 'Girls', label: 'Girls only', hint: `${base.girls}` },
              ]"
            />
          </div>
        </section>

        <!-- 2. Schedule -->
        <section class="card space-y-4 p-4 sm:p-5">
          <div class="flex items-center gap-2.5">
            <span class="grid h-6 w-6 place-items-center rounded-full bg-brand-600 text-xs font-semibold text-white">2</span>
            <h2 class="text-[15px] font-semibold text-ink-900">When?</h2>
          </div>

          <div>
            <p class="section-title mb-2">Days</p>
            <DayPicker v-model="form.days" />
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div>
              <label for="from" class="field-label">From</label>
              <input id="from" v-model="form.from_time" type="time" class="field-input" />
            </div>
            <div>
              <label for="to" class="field-label">To</label>
              <input id="to" v-model="form.to_time" type="time" class="field-input" />
            </div>
          </div>

          <div>
            <label for="notes" class="field-label">Notes <span class="font-normal text-ink-400">(optional)</span></label>
            <input id="notes" v-model="form.notes" class="field-input" placeholder="e.g. Maths special class" />
          </div>
        </section>

        <!-- Desktop buttons -->
        <div class="hidden items-center justify-between gap-3 pt-1 lg:flex">
          <button v-if="slotId" type="button" class="btn-danger" @click="confirmDelete = true">
            <IconTrash class="h-4 w-4" aria-hidden="true" />
            Delete class
          </button>
          <span v-else />
          <div class="flex items-center gap-2">
            <RouterLink :to="{ name: 'Room', params: { room } }" class="btn-ghost">Cancel</RouterLink>
            <button type="submit" class="btn-primary min-w-[9rem]" :disabled="busy">
              <IconLoader v-if="busy" class="h-4 w-4 animate-spin" aria-hidden="true" />
              {{ busy ? 'Saving…' : slotId ? 'Save changes' : 'Add class' }}
            </button>
          </div>
        </div>

        <button v-if="slotId" type="button" class="btn-danger w-full lg:hidden" @click="confirmDelete = true">
          <IconTrash class="h-4 w-4" aria-hidden="true" />
          Delete this class
        </button>
      </div>

      <!-- Sticky live seat-check summary -->
      <aside class="card space-y-4 p-4 sm:p-5 lg:sticky lg:top-6">
        <div class="flex items-center justify-between gap-2">
          <p class="section-title">Live seat check</p>
          <FitBadge v-if="form.classes.length" :fit="check" compact />
        </div>

        <div class="grid grid-cols-3 gap-2 text-center">
          <div class="rounded-xl bg-ink-50 p-2.5">
            <p class="tabular text-xl font-semibold text-ink-900">{{ count.total }}</p>
            <p class="text-2xs text-ink-500">students</p>
          </div>
          <div class="rounded-xl bg-brand-50 p-2.5">
            <p class="tabular text-xl font-semibold text-brand-700">{{ roomSeats.seats }}</p>
            <p class="text-2xs text-brand-800/75">seats</p>
          </div>
          <div
            class="rounded-xl p-2.5"
            :class="
              check.status === 'over'
                ? 'bg-rose-50'
                : check.status === 'tight'
                  ? 'bg-amber-50'
                  : 'bg-emerald-50'
            "
          >
            <p
              class="tabular text-xl font-semibold"
              :class="
                check.status === 'over'
                  ? 'text-rose-700'
                  : check.status === 'tight'
                    ? 'text-amber-800'
                    : 'text-emerald-700'
              "
            >
              {{ check.free }}
            </p>
            <p class="text-2xs text-ink-500">free</p>
          </div>
        </div>

        <p class="text-xs text-ink-500">
          {{ roomName || room }} has <b class="font-medium text-ink-700">{{ benchSummary(roomSeats) }}</b>
          ({{ roomSeats.seats }} seats<template v-if="roomSeats.extra_seats">, +{{ roomSeats.extra_seats }} extra</template>).
        </p>

        <BenchMap
          :short-benches="roomSeats.short_benches"
          :long-benches="roomSeats.long_benches"
          :extra-benches="roomSeats.extra_benches"
          :filled="count.total"
        />
      </aside>

      <!-- Single clean mobile sticky action bar (BottomNav hidden on meta.sub) -->
      <div class="pb-safe fixed inset-x-0 bottom-0 z-30 border-t border-ink-200/80 bg-white/95 px-4 py-3 backdrop-blur-md lg:hidden">
        <div class="mx-auto flex max-w-2xl items-center gap-3">
          <div class="min-w-0 flex-1 leading-tight">
            <p class="tabular text-[14px] font-semibold text-ink-900">{{ count.total }} students</p>
            <p class="truncate text-xs font-medium" :class="statusText.cls">{{ statusText.text }}</p>
          </div>
          <button type="submit" class="btn-primary !h-11 shrink-0 !px-6" :disabled="busy">
            <IconLoader v-if="busy" class="h-4 w-4 animate-spin" aria-hidden="true" />
            {{ busy ? 'Saving…' : 'Save' }}
          </button>
        </div>
      </div>
    </form>

    <ConfirmDialog v-model="confirmDelete" title="Delete this class?" confirm-label="Delete" danger :loading="busy" @confirm="remove">
      This removes the class from {{ roomName || room }}'s timetable. Student records are not affected.
    </ConfirmDialog>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import IconArrowLeft from '~icons/lucide/arrow-left'
import IconCheck from '~icons/lucide/check'
import IconLoader from '~icons/lucide/loader-2'
import IconTrash from '~icons/lucide/trash-2'
import IconX from '~icons/lucide/x'
import { api } from '@/api'
import { forgetLoaded } from '@/composables/useLoad'
import { setPageTitle } from '@/composables/usePageTitle'
import { useToast } from '@/composables/useToast'
import { benchSummary, DAYS, fit } from '@/format'
import BenchMap from '@/components/BenchMap.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import DayPicker from '@/components/DayPicker.vue'
import FitBadge from '@/components/FitBadge.vue'
import FormError from '@/components/FormError.vue'
import LoadError from '@/components/LoadError.vue'
import Segmented from '@/components/Segmented.vue'
import Skeleton from '@/components/Skeleton.vue'
import StudentsSource from '@/components/StudentsSource.vue'

const props = defineProps({ room: { type: String, required: true }, slotId: { type: String, default: null } })
const route = useRoute()
const router = useRouter()
const toast = useToast()

const startDay = DAYS.includes(route.query.day) ? route.query.day : null
const form = reactive({
  class_type: 'Individual',
  gender: 'Boys & Girls',
  days: startDay ? [startDay] : DAYS.slice(0, 6),
  from_time: '16:00',
  to_time: '17:00',
  notes: '',
  classes: [],
})

const options = ref({ standards: [], students: null })
const roomSeats = ref({ seats: 0, extra_seats: 0, short_benches: 0, long_benches: 0, extra_benches: 0 })
const roomName = ref('')
const ready = ref(false)
const loadError = ref('')
const openStandard = ref(null)
const busy = ref(false)
const error = ref('')
const confirmDelete = ref(false)

async function load() {
  loadError.value = ''
  try {
    const [roomData, classData] = await Promise.all([
      api('bb_classcapacity.api.get_room', { name: props.room }),
      api('bb_classcapacity.api.get_classes'),
    ])
    roomSeats.value = roomData.room
    roomName.value = roomData.room.room_name
    options.value = classData
    setPageTitle(props.slotId ? `Edit class · ${roomData.room.room_name}` : `Add class · ${roomData.room.room_name}`)
    if (props.slotId) {
      const s = roomData.slots.find((x) => x.name === props.slotId)
      if (!s) throw new Error('This class was not found. It may have been deleted.')
      Object.assign(form, {
        class_type: s.class_type,
        gender: s.gender,
        days: [...s.days],
        from_time: s.from_time,
        to_time: s.to_time,
        notes: s.notes || '',
        classes: s.classes.map((c) => ({ ...c })),
      })
    }
    openStandard.value = form.classes[0]?.standard || classData.standards[0]?.standard || null
    ready.value = true
  } catch (e) {
    loadError.value = e.message
  }
}
onMounted(load)

const openGroup = computed(() => options.value.standards.find((s) => s.standard === openStandard.value))
const same = (a, b) => a.standard === b.standard && a.batch === b.batch
const isPicked = (b) => form.classes.some((c) => same(c, b))
const pickedIn = (standard) => form.classes.filter((c) => c.standard === standard).length

function pick(b) {
  const entry = { standard: b.standard, batch: b.batch }
  if (form.class_type === 'Individual') {
    form.classes = [entry]
  } else if (isPicked(b)) {
    unpick(b)
  } else {
    form.classes.push(entry)
  }
}
function unpick(c) {
  form.classes = form.classes.filter((x) => !same(x, c))
}

const lookup = computed(() => {
  const map = {}
  for (const s of options.value.standards) for (const b of s.batches) map[`${b.standard}|${b.batch}`] = b
  return map
})
const base = computed(() => {
  let boys = 0
  let girls = 0
  let total = 0
  for (const c of form.classes) {
    const b = lookup.value[`${c.standard}|${c.batch}`]
    if (b) {
      boys += b.boys
      girls += b.girls
      total += b.total
    }
  }
  return { boys, girls, total }
})
const count = computed(() => {
  if (form.gender === 'Boys') return { total: base.value.boys }
  if (form.gender === 'Girls') return { total: base.value.girls }
  return { total: base.value.total }
})
const check = computed(() => fit(count.value.total, roomSeats.value.seats, roomSeats.value.extra_seats))
const statusText = computed(() => {
  if (!form.classes.length) return { text: 'Pick a standard and batch', cls: 'text-ink-500' }
  const f = check.value
  if (f.status === 'ok') return { text: `Fits · ${f.free} seats free`, cls: 'text-emerald-700' }
  if (f.status === 'tight') return { text: 'Fits with extra bench', cls: 'text-amber-700' }
  return { text: `Too many · short by ${-f.free_max}`, cls: 'text-rose-700' }
})

watch(error, (message) => {
  if (message) nextTick(() => document.querySelector('[role="alert"]')?.scrollIntoView({ block: 'center', behavior: 'smooth' }))
})

function problem() {
  if (form.class_type === 'Individual' && form.classes.length !== 1) return 'Pick one standard and batch.'
  if (form.class_type === 'Combined' && form.classes.length < 2) return 'A combined class needs at least two batches. Pick more, or choose Individual.'
  if (!form.days.length) return 'Pick at least one day.'
  if (!form.from_time || !form.to_time) return 'Set the start and end time.'
  if (form.from_time >= form.to_time) return 'The end time must be after the start time.'
  return ''
}

async function save() {
  if (form.class_type === 'Individual' && form.classes.length > 1) form.classes = form.classes.slice(0, 1)
  error.value = problem()
  if (error.value) return
  busy.value = true
  try {
    await api('bb_classcapacity.api.save_slot', { data: { ...form, room: props.room, name: props.slotId } })
    forgetLoaded()
    toast.success(props.slotId ? 'Class updated' : 'Class added')
    router.replace({ name: 'Room', params: { room: props.room } })
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}

async function remove() {
  busy.value = true
  try {
    await api('bb_classcapacity.api.delete_slot', { name: props.slotId })
    forgetLoaded()
    toast.success('Class deleted')
    router.replace({ name: 'Room', params: { room: props.room } })
  } catch (e) {
    confirmDelete.value = false
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>
