<script setup lang="ts">
/** One skeleton per tile of LogsStatTiles, so the row keeps its shape while the first load runs. */
const TILE_COUNT = 8
</script>

<template>
  <ul class="grid shrink-0 grid-cols-8 gap-1.5" aria-hidden="true">
    <li
      v-for="index in TILE_COUNT"
      :key="index"
      class="flex h-[73px] flex-col gap-2 rounded-[var(--radius-inner)] border border-glass-edge bg-glass px-2 pt-2.5"
    >
      <span class="skeleton h-2.5 w-3/4" />
      <span class="skeleton h-4 w-1/2" />
      <span class="skeleton h-2 w-2/3" />
    </li>
  </ul>
</template>
