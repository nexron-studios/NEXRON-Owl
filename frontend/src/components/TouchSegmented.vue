<script setup lang="ts">
import { computed } from 'vue'

interface Option<T> {
  value: T
  label: string
}

const { options } = defineProps<{ label?: string; options: Option<number | string>[] }>()

const model = defineModel<number | string>({ required: true })

const activeIndex = computed(() => options.findIndex((option) => option.value === model.value))
</script>

<template>
  <div>
    <p v-if="label" class="mb-1.5 text-[11px] font-[600] tracking-[0.02em] text-ink-muted uppercase">
      {{ label }}
    </p>
    <!-- Segmentierte Auswahl statt <select>: Ein natives Dropdown ist auf
         einem kapazitiven 7"-Panel kaum treffsicher bedienbar. -->
    <div
      class="relative flex rounded-[var(--radius-inner)] border border-glass-edge bg-glass p-1"
      role="radiogroup"
      :aria-label="label"
    >
      <span
        v-if="activeIndex >= 0"
        class="absolute inset-y-1 left-1 rounded-[14px] bg-glass-strong shadow-[inset_0_1px_0_var(--color-glass-shine)] transition-transform duration-[250ms] ease-out-quart"
        :style="{
          width: `calc((100% - 0.5rem) / ${options.length})`,
          transform: `translateX(${activeIndex * 100}%)`,
        }"
        aria-hidden="true"
      />
      <!-- 48 px – die Untergrenze für ein kapazitives 7"-Panel. -->
      <button
        v-for="option in options"
        :key="String(option.value)"
        type="button"
        role="radio"
        :aria-checked="model === option.value"
        class="relative min-h-12 flex-1 rounded-[14px] text-[13px] font-[600] transition-[color,transform] duration-[120ms] ease-out touch-manipulation active:scale-[0.97]"
        :class="model === option.value ? 'text-ink' : 'text-ink-muted'"
        @click="model = option.value"
      >
        {{ option.label }}
      </button>
    </div>
  </div>
</template>
