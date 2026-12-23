<template>
  <div class="min-h-[100dvh] bg-gradient-to-b from-brand-50 via-white to-ink-50 lg:grid lg:grid-cols-[minmax(0,1.05fr)_minmax(0,1fr)] lg:bg-none lg:bg-white">
    <!-- Desktop brand showcase panel -->
    <aside class="relative hidden overflow-hidden bg-gradient-to-br from-brand-600 via-brand-700 to-brand-900 p-12 text-white lg:flex lg:flex-col">
      <span class="pointer-events-none absolute -right-24 -top-24 h-80 w-80 rounded-full bg-white/10" aria-hidden="true" />
      <span class="pointer-events-none absolute -bottom-32 -left-20 h-96 w-96 rounded-full bg-white/5" aria-hidden="true" />

      <div class="relative flex items-center gap-3">
        <AppMark class="h-11 w-11 rounded-2xl shadow-lg ring-1 ring-white/25" />
        <div class="leading-tight">
          <p class="text-xl font-semibold tracking-tight">Class Capacity</p>
          <p class="text-[13px] text-white/80">Black Building Academy</p>
        </div>
      </div>

      <div class="relative my-auto max-w-md space-y-6">
        <!-- Mini preview card echoing real UI -->
        <div class="rounded-2xl border border-white/15 bg-white/10 p-5 backdrop-blur-sm">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-xs font-medium text-brand-100">Room 01 · First floor</p>
              <p class="mt-0.5 text-2xl font-semibold tabular">42 <span class="text-sm font-normal text-white/75">seats ready</span></p>
            </div>
            <span class="inline-flex items-center gap-1.5 rounded-full bg-emerald-400/20 px-2.5 py-1 text-xs font-medium text-emerald-100 ring-1 ring-inset ring-emerald-300/30">
              <span class="h-1.5 w-1.5 rounded-full bg-emerald-300" />
              Fits · 6 free
            </span>
          </div>
          <div class="mt-4 h-2 overflow-hidden rounded-full bg-white/15">
            <div class="h-full w-4/5 rounded-full bg-white" />
          </div>
          <div class="mt-4 grid grid-cols-2 gap-2.5 text-xs text-white/85">
            <div class="rounded-xl bg-white/10 px-3 py-2">
              <p class="font-semibold text-white">6 Short</p>
              <p class="text-white/70">2 seats each</p>
            </div>
            <div class="rounded-xl bg-white/10 px-3 py-2">
              <p class="font-semibold text-white">10 Long</p>
              <p class="text-white/70">3 seats each</p>
            </div>
          </div>
        </div>

        <div>
          <h2 class="text-3xl font-semibold leading-tight tracking-tight">
            Rooms, benches &amp; seat planning in one clean workspace.
          </h2>
          <p class="mt-3 text-[15px] leading-relaxed text-white/80">
            Check live room availability, preview seating layouts and spot over-capacity batches before classes start.
          </p>
        </div>
      </div>
    </aside>

    <!-- Sign-in column -->
    <div class="pt-safe pb-safe flex min-h-[100dvh] flex-col justify-between px-6 py-8 lg:min-h-screen lg:justify-center lg:px-12">
      <main class="mx-auto flex w-full max-w-sm flex-1 flex-col justify-center lg:flex-none">
        <div class="mb-8 text-center animate-fade-up lg:text-left">
          <AppMark class="mx-auto h-16 w-16 rounded-2xl shadow-pop lg:hidden" />
          <h1 class="mt-5 text-2xl font-semibold tracking-tight text-ink-900 lg:mt-0">
            Sign in to Class Capacity
          </h1>
          <p class="mt-1 text-[14px] text-ink-500">
            Use the same email and password as your academy ERP.
          </p>
        </div>

        <!-- Signed in, but lacks Class Capacity role -->
        <div v-if="denied" class="space-y-4 animate-fade-up">
          <div class="flex gap-3 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-[13px] text-amber-900">
            <IconShieldAlert class="mt-0.5 h-5 w-5 shrink-0 text-amber-600" aria-hidden="true" />
            <p>
              You're signed in as <b>{{ session.user.full_name || session.user.name }}</b>, but this account doesn't have
              access to Class Capacity. Ask an admin for the Class Capacity User or Manager role.
            </p>
          </div>
          <button type="button" class="btn-primary !h-12 w-full" :disabled="busy" @click="switchAccount">
            <IconLogOut class="h-4 w-4" aria-hidden="true" />
            Sign out and use another account
          </button>
        </div>

        <form v-else class="space-y-4 animate-fade-up" novalidate @submit.prevent="submit">
          <p v-if="expired && !error" class="rounded-xl border border-brand-200 bg-brand-50 px-3.5 py-2.5 text-[13px] text-brand-800">
            Please sign in to continue.
          </p>
          <FormError :message="error" />
          <p
            v-if="!online"
            class="flex items-center gap-2 rounded-xl border border-amber-200 bg-amber-50 px-3.5 py-2.5 text-[13px] text-amber-800"
          >
            <IconWifiOff class="h-4 w-4 shrink-0" aria-hidden="true" />
            You're offline. Connect to the internet to sign in.
          </p>

          <div>
            <label for="usr" class="field-label">Email or username</label>
            <div class="relative">
              <IconUser class="pointer-events-none absolute left-3.5 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-ink-400" aria-hidden="true" />
              <input
                id="usr"
                ref="usrInput"
                v-model="usr"
                type="text"
                inputmode="email"
                autocomplete="username"
                autocapitalize="none"
                autocorrect="off"
                spellcheck="false"
                class="field-input !h-12 pl-11"
                placeholder="you@example.com"
                :disabled="busy"
              />
            </div>
          </div>

          <div>
            <div class="flex items-baseline justify-between">
              <label for="pwd" class="field-label">Password</label>
              <span class="text-xs text-ink-400">Need help? Contact admin</span>
            </div>
            <div class="relative">
              <IconLock class="pointer-events-none absolute left-3.5 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-ink-400" aria-hidden="true" />
              <input
                id="pwd"
                v-model="pwd"
                :type="showPassword ? 'text' : 'password'"
                autocomplete="current-password"
                class="field-input !h-12 pl-11 pr-12"
                placeholder="Your ERP password"
                :disabled="busy"
              />
              <button
                type="button"
                class="absolute right-1.5 top-1/2 grid h-9 w-9 -translate-y-1/2 place-items-center rounded-lg text-ink-400 transition hover:bg-ink-100 hover:text-ink-700"
                :aria-label="showPassword ? 'Hide password' : 'Show password'"
                @click="showPassword = !showPassword"
              >
                <IconEyeOff v-if="showPassword" class="h-[18px] w-[18px]" aria-hidden="true" />
                <IconEye v-else class="h-[18px] w-[18px]" aria-hidden="true" />
              </button>
            </div>
          </div>

          <button
            type="submit"
            class="btn-primary !h-12 w-full text-[15px] shadow-fab"
            :disabled="busy || !online"
          >
            <IconLoader v-if="busy" class="h-4 w-4 animate-spin" aria-hidden="true" />
            {{ busy ? 'Signing in…' : 'Sign in' }}
          </button>
        </form>
      </main>

      <footer class="pt-6 text-center lg:pt-8">
        <button
          v-if="canPrompt"
          type="button"
          class="btn-ghost mb-4 !h-9 !rounded-full !px-4 text-[13px]"
          @click="install"
        >
          <IconDownload class="h-4 w-4 text-brand-600" aria-hidden="true" />
          Install the app
        </button>
        <p class="text-xs text-ink-400">Black Building Academy · Class Capacity</p>
      </footer>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import IconDownload from '~icons/lucide/download'
import IconEye from '~icons/lucide/eye'
import IconEyeOff from '~icons/lucide/eye-off'
import IconLoader from '~icons/lucide/loader-2'
import IconLock from '~icons/lucide/lock'
import IconLogOut from '~icons/lucide/log-out'
import IconShieldAlert from '~icons/lucide/shield-alert'
import IconUser from '~icons/lucide/user'
import IconWifiOff from '~icons/lucide/wifi-off'
import { login, safeRedirect, session, signOut } from '@/session'
import { useInstall } from '@/composables/useInstall'
import { useOnline } from '@/composables/useOnline'
import AppMark from '@/components/AppMark.vue'
import FormError from '@/components/FormError.vue'

const route = useRoute()
const online = useOnline()
const { canPrompt, install } = useInstall()

const denied = session.user.name !== 'Guest' && !session.user.has_access
const expired = computed(() => Boolean(route.query.redirect))

const usr = ref('')
const pwd = ref('')
const showPassword = ref(false)
const busy = ref(false)
const error = ref('')
const usrInput = ref(null)

async function submit() {
  error.value = ''
  if (!usr.value.trim() || !pwd.value) {
    error.value = 'Enter your email or username and your password.'
    return
  }
  busy.value = true
  try {
    await login(usr.value.trim(), pwd.value)
    window.location.replace(safeRedirect(route.query.redirect))
  } catch (e) {
    error.value = e.message
    pwd.value = ''
    busy.value = false
  }
}

async function switchAccount() {
  busy.value = true
  await signOut()
  window.location.replace('/class-capacity/login')
}

onMounted(() => usrInput.value?.focus())
</script>
