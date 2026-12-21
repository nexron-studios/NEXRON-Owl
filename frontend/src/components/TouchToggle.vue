<script setup lang="ts">
const model = defineModel<boolean>({ required: true })

defineProps<{ label: string; hint?: string }>()
</script>

<template>
  <!-- Die ganze Zeile ist das Ziel: auf einem 7"-Panel trifft man keine
       11-px-Checkbox, aber immer eine 56 px hohe Zeile. -->
  <button
    type="button"
    class="flex min-h-14 w-full items-center justify-between gap-4 rounded-[var(--radius-inner)] border border-glass-edge bg-glass px-3.5 py-2.5 text-left transition-[background-color,transform] duration-[120ms] ease-out touch-manipulation active:scale-[0.98] active:bg-glass-strong"
    role="switch"
    :aria-checked="model"
    @click="model = !model"
  >
    <span class="flex min-w-0 flex-col gap-0.5">
      <span class="text-[14px] font-[600] text-ink">{{ label }}</span>
      <span v-if="hint" class="text-[12px] leading-[1.3] font-[500] text-ink-muted">{{ hint }}</span>
    </span>
    <span
      class="relative h-8 w-14 flex-none rounded-full transition-colors duration-150 ease-out"
      :class="model ? 'bg-ok' : 'bg-glass-strong'"
      aria-hidden="true"
    >
      <span
        class="absolute top-1 left-1 size-6 rounded-full bg-ink shadow-[0_2px_6px_rgb(0_0_0/0.3)] transition-transform duration-150 ease-out-quart"
        :class="{ 'translate-x-6': model }"
      />
    </span>
  </button>
</template>
