<template>
  <div class="space-y-5 pb-24 lg:pb-0">
    <!-- Desktop header -->
    <div class="hidden items-end justify-between gap-4 lg:flex">
      <div>
        <RouterLink
          :to="room ? { name: 'Room', params: { room } } : { name: 'Rooms' }"
          class="inline-flex items-center gap-1 text-[13px] font-medium text-ink-500 transition hover:text-ink-900"
        >
          <IconArrowLeft class="h-3.5 w-3.5" aria-hidden="true" />
          {{ room ? room : 'Classrooms' }}
        </RouterLink>
        <h1 class="page-title mt-1">{{ room ? `Edit ${room}` : 'New classroom' }}</h1>
        <p class="mt-0.5 text-[13px] text-ink-500">Set benches to calculate seating capacity automatically.</p>
      </div>
    </div>

    <Skeleton v-if="room && !loaded" :rows="2" />

    <form v-else class="grid grid-cols-1 gap-5 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,0.9fr)] lg:items-start" novalidate @submit.prevent="save">
      <div class="space-y-4">
        <FormError :message="error" />

        <!-- Basic info -->
        <section class="card space-y-4 p-4 sm:p-5">
          <h2 class="section-title">Room details</h2>
          <div>
            <label for="room_name" class="field-label">Room name</label>
            <input id="room_name" v-model="form.room_name" class="field-input" placeholder="e.g. Room 1, Hall A" autocomplete="off" />
          </div>
          <div>
            <label for="location" class="field-label">Floor / location <span class="font-normal text-ink-400">(optional)</span></label>
            <input id="location" v-model="form.location" class="field-input" placeholder="e.g. First floor" autocomplete="off" />
          </div>
          <div>
            <label for="notes" class="field-label">Notes <span class="font-normal text-ink-400">(optional)</span></label>
            <textarea id="notes" v-model="form.notes" rows="2" class="field-input" placeholder="e.g. Has projector, AC room" />
          </div>

          <button
            v-if="room"
            type="button"
            role="switch"
            :aria-checked="form.is_active"
            class="flex w-full items-center justify-between gap-4 rounded-xl border border-ink-200/80 bg-ink-50 px-3.5 py-3 text-left transition hover:bg-ink-100/70"
            @click="form.is_active = !form.is_active"
          >
            <div>
              <p class="text-[13px] font-medium text-ink-900">Room is in use</p>
              <p class="text-xs text-ink-500">Turn off if under repair. It stays listed as Inactive.</p>
            </div>
            <span
              class="relative inline-flex h-6 w-11 shrink-0 rounded-full transition-colors"
              :class="form.is_active ? 'bg-brand-600' : 'bg-ink-300'"
            >
              <span
                class="mt-0.5 inline-block h-5 w-5 rounded-full bg-white shadow transition-transform"
                :class="form.is_active ? 'translate-x-[22px]' : 'translate-x-0.5'"
              />
            </span>
          </button>
        </section>

        <!-- Bench counts -->
        <section class="card space-y-4 p-4 sm:p-5">
          <h2 class="section-title">Bench configuration</h2>
          <div class="divide-y divide-ink-100">
            <div v-for="b in BENCHES" :key="b.key" class="flex items-center justify-between gap-4 py-3 first:pt-0 last:pb-0">
              <div class="min-w-0">
                <label :for="b.key" class="block text-[14px] font-medium text-ink-900">{{ b.label }}</label>
                <p class="text-xs text-ink-500">{{ b.hint }}</p>
              </div>
              <div class="flex shrink-0 items-center gap-1.5">
                <button
                  type="button"
                  class="btn-ghost !h-10 !w-10 !p-0 text-lg"
                  :aria-label="`One ${b.noun} fewer`"
                  @click="step(b.key, -1)"
                >
                  −
                </button>
                <input
                  :id="b.key"
                  v-model.number="form[b.key]"
                  type="number"
                  inputmode="numeric"
                  min="0"
                  class="field-input tabular !h-10 w-16 !px-1 text-center text-[15px] font-semibold"
                />
                <button
                  type="button"
                  class="btn-ghost !h-10 !w-10 !p-0 text-lg"
                  :aria-label="`One ${b.noun} more`"
                  @click="step(b.key, 1)"
                >
                  +
                </button>
              </div>
            </div>
          </div>
        </section>

        <!-- Desktop actions -->
        <div class="hidden items-center justify-between gap-3 pt-1 lg:flex">
          <button v-if="room" type="button" class="btn-danger" @click="confirmDelete = true">
            <IconTrash class="h-4 w-4" aria-hidden="true" />
            Delete room
          </button>
          <span v-else />
          <div class="flex items-center gap-2">
            <RouterLink :to="room ? { name: 'Room', params: { room } } : { name: 'Rooms' }" class="btn-ghost">Cancel</RouterLink>
            <button type="submit" class="btn-primary min-w-[9rem]" :disabled="busy">
              <IconLoader v-if="busy" class="h-4 w-4 animate-spin" aria-hidden="true" />
              {{ busy ? 'Saving…' : room ? 'Save changes' : 'Add room' }}
            </button>
          </div>
        </div>

        <button v-if="room" type="button" class="btn-danger w-full lg:hidden" @click="confirmDelete = true">
          <IconTrash class="h-4 w-4" aria-hidden="true" />
          Delete this room
        </button>
      </div>

      <!-- Sticky live preview column -->
      <aside class="card space-y-4 p-4 sm:p-5 lg:sticky lg:top-6">
        <p class="section-title">Live capacity preview</p>
        <div class="grid grid-cols-2 gap-2.5">
          <div class="rounded-xl bg-brand-50 p-3 text-center">
            <p class="tabular text-2xl font-semibold text-brand-700">{{ seats }}</p>
            <p class="text-xs font-medium text-brand-800/80">regular seats</p>
          </div>
          <div class="rounded-xl bg-amber-50 p-3 text-center">
            <p class="tabular text-2xl font-semibold text-amber-800">+{{ extraSeats }}</p>
            <p class="text-xs font-medium text-amber-900/75">extra seats</p>
          </div>
        </div>
        <BenchMap
          :short-benches="count('short_benches')"
          :long-benches="count('long_benches')"
          :extra-benches="count('extra_benches')"
          :filled="0"
        />
      </aside>

      <!-- Mobile sticky save bar (BottomNav hidden on meta.sub) -->
      <div class="pb-safe fixed inset-x-0 bottom-0 z-30 border-t border-ink-200/80 bg-white/95 px-4 py-3 backdrop-blur-md lg:hidden">
        <div class="mx-auto flex max-w-xl items-center gap-3">
          <div class="min-w-0 flex-1 leading-tight">
            <p class="tabular text-[15px] font-semibold text-ink-900">
              {{ seats }} seats<span v-if="extraSeats" class="text-xs font-medium text-brand-600"> +{{ extraSeats }}</span>
            </p>
            <p class="text-xs text-ink-500">{{ totalBenches }} benches total</p>
          </div>
          <button type="submit" class="btn-primary !h-11 shrink-0 !px-6" :disabled="busy">
            <IconLoader v-if="busy" class="h-4 w-4 animate-spin" aria-hidden="true" />
            {{ busy ? 'Saving…' : room ? 'Save' : 'Add room' }}
          </button>
        </div>
      </div>
    </form>

    <ConfirmDialog v-model="confirmDelete" title="Delete this room?" confirm-label="Delete room" danger :loading="busy" @confirm="remove">
      <b>{{ room }}</b> and all classes scheduled inside it will be permanently removed.
    </ConfirmDialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import IconArrowLeft from '~icons/lucide/arrow-left'
import IconLoader from '~icons/lucide/loader-2'
import IconTrash from '~icons/lucide/trash-2'
import { api } from '@/api'
import { forgetLoaded } from '@/composables/useLoad'
import { setPageTitle } from '@/composables/usePageTitle'
import { useToast } from '@/composables/useToast'
import BenchMap from '@/components/BenchMap.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import FormError from '@/components/FormError.vue'
import Skeleton from '@/components/Skeleton.vue'

const props = defineProps({ room: { type: String, default: null } })
const router = useRouter()
const toast = useToast()

const BENCHES = [
  { key: 'short_benches', label: 'Short benches', hint: '2 seats per bench', noun: 'short bench' },
  { key: 'long_benches', label: 'Long benches', hint: '3 seats per bench', noun: 'long bench' },
  { key: 'extra_benches', label: 'Extra benches', hint: '2 seats each, overflow only', noun: 'extra bench' },
]

const form = reactive({ room_name: '', location: '', short_benches: 0, long_benches: 0, extra_benches: 0, is_active: true, notes: '' })
const count = (key) => Math.max(parseInt(form[key]) || 0, 0)
const seats = computed(() => count('short_benches') * 2 + count('long_benches') * 3)
const extraSeats = computed(() => count('extra_benches') * 2)
const totalBenches = computed(() => count('short_benches') + count('long_benches') + count('extra_benches'))

const loaded = ref(false)
const busy = ref(false)
const error = ref('')
const confirmDelete = ref(false)

onMounted(async () => {
  if (!props.room) return
  setPageTitle(`Edit ${props.room}`)
  try {
    const { room } = await api('bb_classcapacity.api.get_room', { name: props.room })
    Object.assign(form, { ...room, is_active: Boolean(room.is_active), notes: room.notes || '', location: room.location || '' })
  } catch (e) {
    error.value = e.message
  }
  loaded.value = true
})

function step(key, n) {
  form[key] = Math.max(count(key) + n, 0)
}

async function save() {
  error.value = ''
  if (!form.room_name.trim()) {
    error.value = 'Give the room a name.'
    return
  }
  busy.value = true
  try {
    const name = await api('bb_classcapacity.api.save_room', {
      data: { ...form, short_benches: count('short_benches'), long_benches: count('long_benches'), extra_benches: count('extra_benches'), name: props.room },
    })
    forgetLoaded()
    toast.success(props.room ? 'Room updated' : 'Room added')
    router.replace({ name: 'Room', params: { room: name } })
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}

async function remove() {
  busy.value = true
  try {
    await api('bb_classcapacity.api.delete_room', { name: props.room })
    forgetLoaded()
    toast.success('Room deleted')
    router.replace({ name: 'Rooms' })
  } catch (e) {
    confirmDelete.value = false
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>
