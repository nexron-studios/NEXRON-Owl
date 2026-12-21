<script setup lang="ts">
import { computed } from "vue";
import { Zap } from "@lucide/vue";
import { useI18n } from "@/composables/useI18n";
import { isLow } from "@/utils/batteries";

const RING_RADIUS = 29;
const RING_LENGTH = 2 * Math.PI * RING_RADIUS;

const { percent, isCharging = false } = defineProps<{
  /** Missing while the part does not report; the ring stays empty and dims. */
  percent?: number;
  isCharging?: boolean;
  sprite: string;
  label: string;
}>();

const { t } = useI18n();

const hasLevel = computed(() => percent !== undefined);
const isLowLevel = computed(() => percent !== undefined && isLow(percent));
</script>

<template>
  <div
    class="relative grid w-[60px] justify-items-center gap-1 transition-opacity duration-300"
    :class="{ 'opacity-40': !hasLevel }"
    role="img"
    :aria-label="
      hasLevel
        ? `${label} ${percent} %${isCharging ? `, ${t('batteries.charging')}` : ''}`
        : `${label} –`
    "
  >
    <div class="relative size-[60px]">
      <svg viewBox="0 0 70 70" class="size-full -rotate-90" aria-hidden="true">
        <circle
          cx="35"
          cy="35"
          :r="RING_RADIUS"
          fill="none"
          stroke-width="5"
          class="stroke-white/10"
        />
        <circle
          v-if="hasLevel"
          cx="35"
          cy="35"
          :r="RING_RADIUS"
          fill="none"
          stroke-width="5"
          stroke-linecap="round"
          class="transition-[stroke-dasharray] duration-300 ease-out"
          :class="isLowLevel ? 'stroke-crit' : 'stroke-ice'"
          :stroke-dasharray="`${((percent ?? 0) / 100) * RING_LENGTH} ${RING_LENGTH}`"
        />
      </svg>
      <span class="absolute inset-0 grid place-items-center" aria-hidden="true">
        <span
          class="size-[46px] bg-[length:9700%_100%] bg-no-repeat [animation:device-turn_30s_steps(96)_infinite]"
          :style="{ backgroundImage: `url(${sprite})` }"
        />
      </span>
    </div>
    <Zap
      v-if="isCharging"
      class="absolute -top-0.5 -right-0.5 size-[18px] fill-current text-ok drop-shadow-[0_0_4px_color-mix(in_srgb,var(--color-ok)_60%,transparent)]"
      aria-hidden="true"
    />
    <span
      class="text-[16px] font-[600] tracking-[-0.02em] tabular-nums"
      :class="isLowLevel ? 'text-crit' : 'text-ink'"
      aria-hidden="true"
    >
      {{ hasLevel ? `${percent}%` : "–" }}
    </span>
    <span
      class="-mt-[3px] max-w-full truncate text-[11px] text-ink-muted"
      aria-hidden="true"
      >{{ label }}</span
    >
  </div>
</template>
