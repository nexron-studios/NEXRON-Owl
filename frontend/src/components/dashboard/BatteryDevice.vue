<script setup lang="ts">
import { computed } from 'vue'
import { Zap } from '@lucide/vue'
import { useDocumentVisibility } from '@vueuse/core'
import DashboardRing from '@/components/dashboard/DashboardRing.vue'
import { useI18n } from '@/composables/useI18n'
import { isLow } from '@/utils/batteries'

const { percent, isCharging = false, label } = defineProps<{
  /** Missing while the part does not report; the ring stays empty and dims. */
  percent?: number
  isCharging?: boolean
  sprite: string
  label: string
}>()

const { t } = useI18n()
const visibility = useDocumentVisibility()

const hasLevel = computed(() => percent !== undefined)
const isLowLevel = computed(() => percent !== undefined && isLow(percent))
const ariaLabel = computed(() => {
  if (percent === undefined) return t('batteries.unknown', { label })
  return `${label} ${percent} %${isCharging ? `, ${t('batteries.charging')}` : ''}`
})
</script>

<template>
  <div
    class="relative grid w-[60px] justify-items-center gap-1 transition-opacity duration-300"
    :class="{ 'opacity-40': !hasLevel }"
    role="img"
    :aria-label="ariaLabel"
  >
    <DashboardRing
      class="size-[60px]"
      :fill="hasLevel ? (percent ?? 0) / 100 : undefined"
      :tone="isLowLevel ? 'crit' : 'ice'"
    >
      <span
        class="size-[46px] bg-[length:9700%_100%] bg-no-repeat [animation:device-turn_30s_steps(96)_infinite]"
        :class="{ '[animation-play-state:paused]': visibility === 'hidden' }"
        :style="{ backgroundImage: `url(${sprite})` }"
      />
    </DashboardRing>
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
      {{ hasLevel ? `${percent}%` : '–' }}
    </span>
    <span class="-mt-[3px] max-w-full truncate text-[11px] text-ink-muted" aria-hidden="true">
      {{ label }}
    </span>
  </div>
</template>
