<template>
  <header class="pt-safe sticky top-0 z-20 border-b border-ink-200/70 bg-white/90 backdrop-blur-md lg:hidden">
    <div class="flex h-14 items-center gap-1 px-2">
      <template v-if="route.meta.sub">
        <button
          type="button"
          class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-ink-700 transition active:bg-ink-100"
          aria-label="Back"
          @click="goBack"
        >
          <IconChevronLeft class="h-6 w-6" aria-hidden="true" />
        </button>
        <h1 class="min-w-0 flex-1 truncate text-[16px] font-semibold text-ink-900">
          {{ pageTitle || route.meta.title }}
        </h1>
        <span class="w-10 shrink-0" aria-hidden="true" />
      </template>
      <template v-else>
        <RouterLink :to="{ name: 'Rooms' }" class="flex min-w-0 flex-1 items-center gap-2.5 px-2">
          <AppMark class="h-8 w-8 rounded-[9px] shadow-sm" />
          <span class="truncate text-[16px] font-semibold tracking-tight text-ink-900">Class Capacity</span>
        </RouterLink>
        <UserMenu compact class="shrink-0" />
      </template>
    </div>
  </header>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import IconChevronLeft from '~icons/lucide/chevron-left'
import { pageTitle } from '@/composables/usePageTitle'
import AppMark from '@/components/AppMark.vue'
import UserMenu from '@/components/UserMenu.vue'

const route = useRoute()
const router = useRouter()

function goBack() {
  if (window.history.state?.back) router.back()
  else router.push({ name: route.meta.back || 'Rooms' })
}
</script>
