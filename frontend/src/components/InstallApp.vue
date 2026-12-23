<template>
  <div v-if="canPrompt || showIOSHint" class="card p-4">
    <div class="flex items-center gap-3">
      <AppMark class="h-10 w-10 rounded-xl shadow-sm" />
      <div class="min-w-0 flex-1">
        <p class="text-[14px] font-semibold text-ink-900">Install Class Capacity</p>
        <p v-if="canPrompt" class="text-xs text-ink-500">Launch full screen right from your home screen.</p>
        <p v-else class="text-xs text-ink-500">In Safari, tap Share then “Add to Home Screen”.</p>
      </div>
      <button v-if="canPrompt" type="button" class="btn-primary !h-9 shrink-0 !px-3.5 text-[13px]" @click="install">Install</button>
    </div>
  </div>
</template>

<script setup>
import { useInstall } from '@/composables/useInstall'
import AppMark from '@/components/AppMark.vue'

const { canPrompt, showIOSHint, install } = useInstall()
</script>
