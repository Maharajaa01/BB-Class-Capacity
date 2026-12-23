<template>
  <div class="card py-6">
    <StateMessage
      :icon="IconSearch"
      title="This page doesn't exist"
      message="The link may be old, or the room may have been deleted."
    >
      <RouterLink :to="{ name: 'Rooms' }" class="btn-primary">Back to classrooms</RouterLink>
    </StateMessage>
  </div>
</template>

<script setup>
import IconSearch from '~icons/lucide/search-x'
import StateMessage from '@/components/StateMessage.vue'
</script>
