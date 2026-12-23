<template>
  <RouterView v-if="route.meta.public" />
  <div v-else class="min-h-[100dvh] bg-ink-50">
    <OfflineBanner />
    <SideNav />
    <TopBar />
    <main
      class="lg:pl-64"
      :class="route.meta.sub ? 'pb-8 lg:pb-12' : 'pb-[calc(env(safe-area-inset-bottom)+5.5rem)] lg:pb-12'"
    >
      <div class="mx-auto w-full max-w-6xl px-4 py-4 sm:px-6 lg:px-8 lg:py-7">
        <RouterView v-slot="{ Component }">
          <Transition name="page" mode="out-in">
            <component :is="Component" :key="route.fullPath" />
          </Transition>
        </RouterView>
      </div>
    </main>
    <BottomNav v-if="!route.meta.sub" />
  </div>
  <UpdateBanner />
  <ToastHost />
</template>

<script setup>
import { useRoute } from 'vue-router'
import SideNav from '@/components/SideNav.vue'
import TopBar from '@/components/TopBar.vue'
import BottomNav from '@/components/BottomNav.vue'
import OfflineBanner from '@/components/OfflineBanner.vue'
import UpdateBanner from '@/components/UpdateBanner.vue'
import ToastHost from '@/components/ToastHost.vue'

const route = useRoute()
</script>
