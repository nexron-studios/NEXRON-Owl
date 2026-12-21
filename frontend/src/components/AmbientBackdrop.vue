<script setup lang="ts">
defineProps<{
  /** Music off, unavailable or backend offline: the cover glow steps back. */
  isDimmed: boolean
}>()
</script>

<template>
  <!-- 1.4 s is a deliberate exception to the 300 ms rule: a background drift, not UI feedback. -->
  <div
    aria-hidden="true"
    class="pointer-events-none fixed -inset-[20%] -z-10 blur-[70px] saturate-[1.15] *:absolute *:rounded-full *:transition-[background-color,opacity] *:duration-[1400ms] *:ease-out-quart"
  >
    <i class="top-0 left-[6%] h-[420px] w-[480px] bg-ambient-base opacity-[0.28]" />
    <i
      class="top-[2%] left-1/2 h-[440px] w-[540px] bg-(--ambient-1)"
      :class="isDimmed ? 'opacity-10' : 'opacity-[0.42]'"
    />
    <i
      class="top-[18%] left-[70%] h-[380px] w-[440px] bg-(--ambient-2)"
      :class="isDimmed ? 'opacity-10' : 'opacity-[0.32]'"
    />
    <i class="top-[62%] left-[8%] h-[360px] w-[520px] bg-coral opacity-[0.22]" />
    <i class="top-[66%] left-[40%] h-[360px] w-[520px] bg-blue opacity-[0.26]" />
  </div>
</template>
