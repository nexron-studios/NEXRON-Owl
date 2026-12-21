<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from '@/composables/useI18n'
import { useSystemStats } from '@/composables/useSystemStats'
import { gaugeKindList, gaugesOf } from '@/utils/systemGauges'

const RING_RADIUS = 29
const RING_LENGTH = 2 * Math.PI * RING_RADIUS

const { locale, t } = useI18n()
const { stats, state } = useSystemStats()

const gauges = computed(() => (stats.value ? gaugesOf(stats.value, locale.value) : []))
const isLoading = computed(() => state.value === 'loading')
const isUnavailable = computed(() => state.value === 'unavailable')

const subOf = (details: string[], isHot: boolean, kind: string): string => {
  if (isHot) return t('system.hot')
  if (details.length) return kind === 'ram' ? t('system.ofTotal', { total: details[0] ?? '' }) : details.join(' · ')
  return t(`system.caption.${kind as 'cpu' | 'gpu' | 'ram'}`)
}
</script>

<template>
  <section
    class="glass grid h-full min-h-0 grid-rows-3 px-3.5 py-1.5"
    :aria-label="t('system.region')"
    :aria-busy="isLoading"
  >
    <div
      v-for="(kind, index) in gaugeKindList"
      :key="kind"
      class="flex min-w-0 items-center gap-3"
      :class="{ 'border-t border-white/8': index > 0 }"
    >
      <div class="relative size-11 flex-none">
        <svg viewBox="0 0 70 70" class="size-full -rotate-90" aria-hidden="true">
          <circle cx="35" cy="35" :r="RING_RADIUS" fill="none" stroke-width="5" class="stroke-white/10" />
          <circle
            v-if="gauges[index]?.fill"
            cx="35"
            cy="35"
            :r="RING_RADIUS"
            fill="none"
            stroke-width="5"
            stroke-linecap="round"
            class="transition-[stroke-dasharray] duration-300 ease-out"
            :class="gauges[index]?.isHot ? 'stroke-warn' : 'stroke-ice'"
            :stroke-dasharray="`${(gauges[index]?.fill ?? 0) * RING_LENGTH} ${RING_LENGTH}`"
          />
        </svg>
        <span
          class="absolute inset-0 grid place-items-center text-[11px] font-[600] tracking-[0.02em] text-ink-muted uppercase"
        >
          {{ t(`system.label.${kind}`) }}
        </span>
      </div>

      <div v-if="isLoading" class="grid gap-1.5">
        <span class="skeleton h-[18px] w-[60px]" />
        <span class="skeleton h-3 w-[70px]" />
      </div>
      <div v-else class="min-w-0">
        <p class="text-[20px] leading-[1.1] font-[600] tracking-[-0.03em] text-ink tabular-nums">
          <template v-if="!isUnavailable && gauges[index]?.value">
            {{ gauges[index]?.value
            }}<small class="ml-[3px] text-[12px] font-[500] tracking-normal text-ink-muted">{{
              gauges[index]?.unit
            }}</small>
          </template>
          <template v-else>–</template>
        </p>
        <p
          class="mt-px truncate text-[11px] font-[500]"
          :class="gauges[index]?.isHot ? 'text-warn' : 'text-ink-subtle'"
        >
          {{
            isUnavailable || !gauges[index]?.value
              ? t(kind === 'gpu' && stats ? 'system.noGpu' : 'system.noData')
              : subOf(gauges[index]?.details ?? [], gauges[index]?.isHot ?? false, kind)
          }}
        </p>
      </div>
    </div>
  </section>
</template>
