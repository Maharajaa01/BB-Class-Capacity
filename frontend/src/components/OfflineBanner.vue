<template>
  <div v-if="!online" role="status" class="flex items-center justify-center gap-2 bg-ink-900 px-4 py-2 text-[13px] font-medium text-white">
    <IconWifiOff class="h-4 w-4 shrink-0 text-amber-400" aria-hidden="true" />
    <span>You're offline. Viewed screens remain available; changes require a connection.</span>
  </div>
</template>

<script setup>
import IconWifiOff from '~icons/lucide/wifi-off'
import { useOnline } from '@/composables/useOnline'

const online = useOnline()
</script>
