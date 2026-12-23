<template>
  <div class="space-y-3">
    <div class="rounded-xl border border-ink-200/80 bg-ink-50/70 p-3">
      <p class="mb-2.5 rounded-lg border border-ink-200/70 bg-white py-1 text-center text-2xs font-semibold uppercase tracking-wider text-ink-500">
        Board / Teacher desk
      </p>
      <div v-if="benches.length" class="grid grid-cols-2 gap-2.5">
        <div class="space-y-1.5">
          <Bench v-for="b in left" :key="b.i" :bench="b" />
        </div>
        <div class="space-y-1.5">
          <Bench v-for="b in right" :key="b.i" :bench="b" />
        </div>
      </div>
      <p v-else class="py-6 text-center text-xs text-ink-500">Add benches to preview seating layout.</p>
    </div>

    <!-- Legend -->
    <div v-if="benches.length" class="flex flex-wrap items-center gap-x-3.5 gap-y-1.5 text-2xs font-medium text-ink-500">
      <span class="inline-flex items-center gap-1.5">
        <span class="h-2.5 w-2.5 rounded-full bg-brand-600" aria-hidden="true" />
        Occupied
      </span>
      <span class="inline-flex items-center gap-1.5">
        <span class="h-2.5 w-2.5 rounded-full bg-ink-200" aria-hidden="true" />
        Free seat
      </span>
      <span v-if="extraBenches > 0" class="inline-flex items-center gap-1.5">
        <span class="h-2.5 w-2.5 rounded-full border border-dashed border-amber-500 bg-amber-100" aria-hidden="true" />
        Extra bench
      </span>
      <span v-if="overflow > 0" class="inline-flex items-center gap-1.5 font-semibold text-rose-600">
        <span class="h-2.5 w-2.5 rounded-full bg-rose-500" aria-hidden="true" />
        +{{ overflow }} without seat
      </span>
    </div>
  </div>
</template>

<script setup>
import { computed, h } from 'vue'

const props = defineProps({
  shortBenches: { type: Number, default: 0 },
  longBenches: { type: Number, default: 0 },
  extraBenches: { type: Number, default: 0 },
  filled: { type: Number, default: 0 },
})

const benches = computed(() => {
  const out = []
  let seat = 0
  const add = (count, size, kind) => {
    for (let n = 0; n < count; n++) {
      out.push({ i: out.length, size, kind, first: seat })
      seat += size
    }
  }
  add(props.shortBenches, 2, 'short')
  add(props.longBenches, 3, 'long')
  add(props.extraBenches, 2, 'extra')
  return out
})

const regularSeats = computed(() => props.shortBenches * 2 + props.longBenches * 3)
const maxSeats = computed(() => regularSeats.value + props.extraBenches * 2)
const overflow = computed(() => Math.max(0, props.filled - maxSeats.value))

const left = computed(() => {
  const b = benches.value
  const shorts = b.filter((x) => x.kind !== 'long')
  const longs = b.filter((x) => x.kind === 'long')
  if (shorts.length && longs.length) return shorts
  return b.slice(0, Math.ceil(b.length / 2))
})
const right = computed(() => {
  const b = benches.value
  const shorts = b.filter((x) => x.kind !== 'long')
  const longs = b.filter((x) => x.kind === 'long')
  if (shorts.length && longs.length) return longs
  return b.slice(Math.ceil(b.length / 2))
})

const Bench = (p) => {
  const b = p.bench
  const used = b.first < props.filled
  const isExtra = b.kind === 'extra'
  const dots = Array.from({ length: b.size }, (_, s) => {
    const taken = b.first + s < props.filled
    const dotClass = taken
      ? isExtra
        ? 'bg-amber-500'
        : overflow.value > 0
          ? 'bg-rose-500'
          : 'bg-brand-600'
      : 'bg-ink-200'
    return h('span', { class: ['h-2.5 w-2.5 rounded-full transition-colors', dotClass] })
  })
  const frameClass = isExtra
    ? used
      ? 'border-dashed border-amber-300 bg-amber-50/90'
      : 'border-dashed border-ink-300 bg-white'
    : used
      ? overflow.value > 0
        ? 'border-rose-200 bg-rose-50/70'
        : 'border-brand-200 bg-brand-50/70'
      : 'border-ink-200/80 bg-white'

  return h(
    'div',
    {
      class: ['flex items-center justify-center gap-1.5 rounded-lg border px-1.5 py-2 transition-colors', frameClass],
    },
    isExtra ? [...dots, h('span', { class: 'ml-0.5 text-[10px] font-medium text-ink-400' }, 'extra')] : dots,
  )
}
Bench.props = ['bench']
</script>
