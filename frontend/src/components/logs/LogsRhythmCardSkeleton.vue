<script setup lang="ts">
/** The heatmap block and one line per fact of LogsRhythmCard. */
const FACT_COUNT = 3
</script>

<template>
  <section class="glass flex min-h-0 flex-1 flex-col gap-2.5 px-4 pt-3.5 pb-3" aria-hidden="true">
    <span class="skeleton h-3.5 w-1/2" />
    <span class="skeleton h-[113px]" />
    <div v-for="index in FACT_COUNT" :key="index" class="flex justify-between border-t border-glass-edge py-2">
      <span class="skeleton h-3 w-2/5" />
      <span class="skeleton h-3 w-12" />
    </div>
  </section>
</template>
