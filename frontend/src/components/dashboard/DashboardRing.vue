<script setup lang="ts">
const RING_RADIUS = 29
const RING_LENGTH = 2 * Math.PI * RING_RADIUS

const TONE_CLASS = {
  ice: 'stroke-ice',
  warn: 'stroke-warn',
  crit: 'stroke-crit',
} as const

defineProps<{
  /** 0 to 1; missing leaves only the track. */
  fill?: number
  tone: keyof typeof TONE_CLASS
}>()
</script>

<template>
  <div class="relative">
    <svg viewBox="0 0 70 70" class="size-full -rotate-90" aria-hidden="true">
      <circle cx="35" cy="35" :r="RING_RADIUS" fill="none" stroke-width="5" class="stroke-white/10" />
      <!-- stroke-dasharray only repaints, no layout: a deliberate exception to transform/opacity. -->
      <circle
        v-if="fill"
        cx="35"
        cy="35"
        :r="RING_RADIUS"
        fill="none"
        stroke-width="5"
        stroke-linecap="round"
        class="transition-[stroke-dasharray] duration-300 ease-out"
        :class="TONE_CLASS[tone]"
        :stroke-dasharray="`${fill * RING_LENGTH} ${RING_LENGTH}`"
      />
    </svg>
    <div class="absolute inset-0 grid place-items-center">
      <slot />
    </div>
  </div>
</template>
