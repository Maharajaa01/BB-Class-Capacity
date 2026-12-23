<template>
  <aside class="fixed inset-y-0 left-0 z-30 hidden w-64 flex-col border-r border-ink-200/80 bg-white lg:flex" aria-label="Main navigation">
    <!-- Brand -->
    <RouterLink :to="{ name: 'Rooms' }" class="flex h-16 items-center gap-2.5 px-5">
      <AppMark class="h-8 w-8 rounded-lg shadow-sm" />
      <div class="min-w-0 leading-tight">
        <p class="truncate text-[15px] font-semibold tracking-tight text-ink-900">Class Capacity</p>
        <p class="truncate text-2xs text-ink-500">Black Building Academy</p>
      </div>
    </RouterLink>

    <!-- Primary CTA -->
    <div v-if="session.canEdit()" class="px-4 pb-3 pt-1">
      <RouterLink :to="{ name: 'RoomNew' }" class="btn-primary w-full">
        <IconPlus class="h-4 w-4" aria-hidden="true" />
        Add room
      </RouterLink>
    </div>

    <!-- Navigation -->
    <nav class="flex-1 space-y-5 overflow-y-auto px-3 py-2" aria-label="Pages">
      <div>
        <p class="px-3 pb-1.5 text-2xs font-semibold uppercase tracking-wider text-ink-400">Workspace</p>
        <div class="space-y-0.5">
          <RouterLink
            v-for="item in nav"
            :key="item.key"
            :to="item.to"
            class="flex h-9 items-center gap-3 rounded-lg px-3 text-[14px] font-medium transition"
            :class="on(item) ? 'bg-ink-100 text-ink-900' : 'text-ink-600 hover:bg-ink-50 hover:text-ink-900'"
            :aria-current="on(item) ? 'page' : undefined"
          >
            <component
              :is="item.icon"
              class="h-[18px] w-[18px] shrink-0"
              :class="on(item) ? 'text-brand-600' : 'text-ink-400'"
              :stroke-width="on(item) ? 2.1 : 1.75"
              aria-hidden="true"
            />
            {{ item.label }}
          </RouterLink>
        </div>
      </div>

      <div v-if="session.canEdit()">
        <p class="px-3 pb-1.5 text-2xs font-semibold uppercase tracking-wider text-ink-400">Admin</p>
        <a
          href="/app/class-capacity"
          class="flex h-9 items-center gap-3 rounded-lg px-3 text-[14px] font-medium text-ink-600 transition hover:bg-ink-50 hover:text-ink-900"
        >
          <IconExternalLink class="h-[18px] w-[18px] shrink-0 text-ink-400" :stroke-width="1.75" aria-hidden="true" />
          Open ERP Desk
        </a>
      </div>
    </nav>

    <!-- Account footer -->
    <div class="border-t border-ink-100 p-3">
      <div class="flex items-center gap-3 rounded-xl px-2 py-2">
        <UserMenu avatar-only />
        <div class="min-w-0 flex-1">
          <p class="truncate text-[13px] font-medium text-ink-900">{{ session.user.full_name }}</p>
          <p class="truncate text-xs text-ink-500">{{ session.canEdit() ? 'Capacity Manager' : 'View only' }}</p>
        </div>
      </div>
      <button
        type="button"
        class="mt-1 flex h-9 w-full items-center gap-3 rounded-lg px-3 text-[13px] font-medium text-ink-500 transition hover:bg-rose-50 hover:text-rose-600"
        @click="askSignOut = true"
      >
        <IconLogOut class="h-4 w-4" aria-hidden="true" />
        Sign out
      </button>
    </div>

    <ConfirmDialog v-model="askSignOut" title="Sign out?" confirm-label="Sign out" danger @confirm="logout">
      You'll need to sign in again with your academy ERP account.
    </ConfirmDialog>
  </aside>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import IconPlus from '~icons/lucide/plus'
import IconLogOut from '~icons/lucide/log-out'
import IconExternalLink from '~icons/lucide/external-link'
import { nav } from '@/nav'
import { logout, session } from '@/session'
import AppMark from '@/components/AppMark.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import UserMenu from '@/components/UserMenu.vue'

const route = useRoute()
const askSignOut = ref(false)
const on = (item) => item.match.includes(route.name)
</script>
