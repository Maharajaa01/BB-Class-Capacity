<template>
  <button
    v-if="compact"
    type="button"
    class="flex h-10 w-10 items-center justify-center rounded-full transition hover:bg-ink-100 active:scale-95"
    :aria-label="`Account: ${session.user.full_name}. Tap to sign out.`"
    @click="open = true"
  >
    <img
      v-if="session.user.image"
      :src="session.user.image"
      :alt="session.user.full_name"
      class="h-8 w-8 rounded-full object-cover ring-1 ring-ink-200"
    />
    <span
      v-else
      class="flex h-8 w-8 items-center justify-center rounded-full bg-brand-50 text-xs font-semibold text-brand-700 ring-1 ring-brand-200/70"
    >
      {{ initials }}
    </span>
  </button>

  <template v-else>
    <img
      v-if="session.user.image"
      :src="session.user.image"
      :alt="session.user.full_name"
      class="h-9 w-9 shrink-0 rounded-full object-cover ring-1 ring-ink-200"
    />
    <span
      v-else
      class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-brand-50 text-[13px] font-semibold text-brand-700 ring-1 ring-brand-200/70"
    >
      {{ initials }}
    </span>
  </template>

  <Teleport to="body">
    <Transition
      enter-active-class="transition duration-150 ease-out"
      enter-from-class="opacity-0"
      leave-active-class="transition duration-100 ease-in"
      leave-to-class="opacity-0"
    >
      <div
        v-if="open"
        class="fixed inset-0 z-[70] flex items-end justify-center bg-ink-900/40 backdrop-blur-[2px] sm:items-center sm:p-4"
        role="dialog"
        aria-modal="true"
        @click.self="open = false"
      >
        <div class="w-full max-w-sm animate-sheet-up rounded-t-3xl bg-white p-5 shadow-pop sm:animate-scale-in sm:rounded-2xl">
          <div class="flex items-center gap-3">
            <img
              v-if="session.user.image"
              :src="session.user.image"
              :alt="session.user.full_name"
              class="h-11 w-11 shrink-0 rounded-full object-cover ring-1 ring-ink-200"
            />
            <span
              v-else
              class="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-brand-50 text-[15px] font-semibold text-brand-700 ring-1 ring-brand-200/70"
            >
              {{ initials }}
            </span>
            <div class="min-w-0 flex-1">
              <p class="truncate text-[15px] font-semibold text-ink-900">{{ session.user.full_name }}</p>
              <p class="truncate text-xs text-ink-500">{{ session.canEdit() ? 'Capacity Manager' : 'View only' }}</p>
            </div>
          </div>

          <div class="mt-4 space-y-2 border-t border-ink-100 pt-4">
            <a
              v-if="session.canEdit()"
              href="/app/class-capacity"
              class="btn-ghost w-full justify-start"
            >
              <IconExternalLink class="h-4 w-4 text-ink-400" aria-hidden="true" />
              Open ERP Desk
            </a>
            <button type="button" class="btn-danger w-full justify-start" @click="logout">
              <IconLogOut class="h-4 w-4" aria-hidden="true" />
              Sign out
            </button>
          </div>
          <button type="button" class="btn-subtle mt-2 w-full" @click="open = false">Close</button>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, ref } from 'vue'
import IconLogOut from '~icons/lucide/log-out'
import IconExternalLink from '~icons/lucide/external-link'
import { logout, session } from '@/session'

defineProps({ compact: Boolean, avatarOnly: Boolean })

const open = ref(false)
const initials = computed(() => {
  const parts = String(session.user.full_name || 'U').trim().split(/\s+/)
  return ((parts[0]?.[0] || '') + (parts.length > 1 ? parts[parts.length - 1][0] : '')).toUpperCase()
})
</script>
