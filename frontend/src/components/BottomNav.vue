<template>
  <nav
    class="pb-safe fixed inset-x-0 bottom-0 z-30 border-t border-ink-200/80 bg-white/95 backdrop-blur-md lg:hidden"
    aria-label="Main"
  >
    <div class="mx-auto grid h-16 max-w-md items-stretch" :class="session.canEdit() ? 'grid-cols-4' : 'grid-cols-3'">
      <RouterLink
        v-for="item in nav"
        :key="item.key"
        :to="item.to"
        class="relative flex flex-col items-center justify-center gap-0.5 text-[11px] font-medium transition active:scale-95"
        :class="on(item) ? 'text-brand-600' : 'text-ink-500'"
        :aria-current="on(item) ? 'page' : undefined"
      >
        <span
          class="flex h-7 w-12 items-center justify-center rounded-full transition"
          :class="on(item) ? 'bg-brand-50' : ''"
        >
          <component :is="item.icon" class="h-5 w-5" :stroke-width="on(item) ? 2.2 : 1.75" aria-hidden="true" />
        </span>
        {{ item.shortLabel }}
      </RouterLink>
      <RouterLink
        v-if="session.canEdit()"
        :to="{ name: 'RoomNew' }"
        class="flex flex-col items-center justify-center gap-0.5 text-[11px] font-medium text-ink-500 transition active:scale-95"
        aria-label="Add room"
      >
        <span class="flex h-7 w-12 items-center justify-center rounded-full bg-brand-600 text-white shadow-sm">
          <IconPlus class="h-5 w-5" :stroke-width="2.4" aria-hidden="true" />
        </span>
        Add
      </RouterLink>
    </div>
  </nav>
</template>

<script setup>
import { useRoute } from 'vue-router'
import IconPlus from '~icons/lucide/plus'
import { nav } from '@/nav'
import { session } from '@/session'

const route = useRoute()
const on = (item) => item.match.includes(route.name)
</script>
