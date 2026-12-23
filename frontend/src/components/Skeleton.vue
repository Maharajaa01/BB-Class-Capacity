<template>
  <div aria-busy="true" aria-label="Loading" class="space-y-4">
    <div v-if="stats" class="grid grid-cols-2 gap-3 lg:grid-cols-4">
      <div v-for="n in stats" :key="n" class="card flex items-center gap-3 p-4">
        <div class="relative h-10 w-10 shrink-0 overflow-hidden rounded-xl bg-ink-100">
          <div class="shimmer" />
        </div>
        <div class="min-w-0 flex-1 space-y-2">
          <div class="relative h-5 w-14 overflow-hidden rounded-md bg-ink-100"><div class="shimmer" /></div>
          <div class="relative h-3 w-20 overflow-hidden rounded-md bg-ink-100"><div class="shimmer" /></div>
        </div>
      </div>
    </div>
    <div :class="grid ? 'grid gap-3 md:grid-cols-2 lg:grid-cols-3' : 'space-y-3'">
      <div v-for="n in rows" :key="n" class="card space-y-3 p-4">
        <div class="flex items-center gap-3">
          <div class="relative h-10 w-10 shrink-0 overflow-hidden rounded-xl bg-ink-100"><div class="shimmer" /></div>
          <div class="min-w-0 flex-1 space-y-2">
            <div class="relative h-4 w-2/3 overflow-hidden rounded-md bg-ink-100"><div class="shimmer" /></div>
            <div class="relative h-3 w-1/2 overflow-hidden rounded-md bg-ink-100"><div class="shimmer" /></div>
          </div>
        </div>
        <div class="relative h-12 w-full overflow-hidden rounded-xl bg-ink-100"><div class="shimmer" /></div>
        <div class="relative h-3 w-4/5 overflow-hidden rounded-md bg-ink-100"><div class="shimmer" /></div>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  rows: { type: Number, default: 3 },
  stats: { type: Number, default: 0 },
  grid: Boolean,
})
</script>

<style scoped>
.shimmer {
  position: absolute;
  inset: 0;
  transform: translateX(-100%);
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.72), transparent);
  animation: shimmer 1.4s infinite;
}
</style>
