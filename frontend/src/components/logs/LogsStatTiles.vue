<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from '@/composables/useI18n'
import { modelLabel } from '@/theme/models'
import { totalOf } from '@/utils/tokens'
import type { LogSummary } from '@/api/types'
import {
  CalendarCheck,
  Clock,
  Coins,
  Flame,
  Layers,
  MessageSquare,
  Sparkles,
  Trophy,
  type LucideIcon,
} from '@lucide/vue'

const { summary, compact, decimal } = defineProps<{
  summary: LogSummary
  compact: Intl.NumberFormat
  decimal: Intl.NumberFormat
}>()

const { language, t } = useI18n()

/**
 * Acht Kennzahlen als Kachelreihe – acht Zahlen sind keine acht Balken wert.
 * `hint` erklärt, worauf sich die Zahl bezieht, ohne die Kachel zuzutexten.
 */
interface Tile {
  key: string
  label: string
  value: string
  icon: LucideIcon
  /** Rohwert, wo die Kachel einen aufbereiteten zeigt. */
  title?: string
  hint?: string
}

const tiles = computed<Tile[]>(() => {
  const data = summary.insights
  const days = summary.days

  return [
    {
      key: 'sessions',
      icon: Layers,
      label: t('logs.sessions'),
      value: decimal.format(data.sessions),
    },
    {
      key: 'messages',
      icon: MessageSquare,
      label: t('logs.messages'),
      value: decimal.format(data.messages),
    },
    {
      key: 'tokens',
      icon: Coins,
      label: t('logs.totalTokens'),
      value: compact.format(totalOf(summary.totals)),
      hint: t('logs.cacheIncluded'),
    },
    {
      key: 'days',
      icon: CalendarCheck,
      label: t('logs.activeDays'),
      value: decimal.format(data.active_days),
      hint: t('logs.ofDays', { days }),
    },
    {
      key: 'streak',
      icon: Flame,
      label: t('logs.currentStreak'),
      value: `${decimal.format(data.current_streak)} ${t('unit.dayShort')}`,
      hint: t('logs.daysInRow'),
    },
    {
      key: 'longest',
      icon: Trophy,
      label: t('logs.longestStreak'),
      value: `${decimal.format(data.longest_streak)} ${t('unit.dayShort')}`,
      hint: t('logs.inRange'),
    },
    {
      key: 'peak',
      icon: Clock,
      label: t('logs.peakHour'),
      value: data.peak_hour === null ? '–' : `${data.peak_hour}:00`,
      hint: t('logs.mostMessages'),
    },
    {
      key: 'model',
      icon: Sparkles,
      label: t('logs.topModel'),
      value: data.top_model ? modelLabel(data.top_model, language.value) : '–',
      title: data.top_model ?? undefined,
      hint: data.top_model
        ? t('logs.messageShare', {
            percent: Math.round((data.top_model_messages / Math.max(1, data.messages)) * 100),
          })
        : undefined,
    },
  ]
})
</script>

<template>
  <!-- Acht Zahlen als Kachelreihe: acht Balken wären dieselbe Information
       mit mehr Farbe und weniger Ruhe. -->
  <ul class="grid shrink-0 grid-cols-8 gap-1.5">
    <li
      v-for="tile in tiles"
      :key="tile.key"
      class="min-w-0 rounded-[var(--radius-inner)] border border-glass-edge bg-glass px-2 pt-2 pb-2 shadow-[inset_0_1px_0_var(--color-glass-shine)] backdrop-blur-[28px] backdrop-saturate-[1.6]"
    >
      <p class="flex min-w-0 items-center gap-1 text-[11px] font-[500] text-ink-muted">
        <component :is="tile.icon" class="size-3 flex-none" aria-hidden="true" />
        <span class="truncate">{{ tile.label }}</span>
      </p>
      <p
        class="mt-0.5 truncate text-[18px] leading-[1.2] font-[600] tracking-[-0.02em] text-ink tabular-nums"
        :title="tile.title"
      >
        {{ tile.value }}
      </p>
      <p v-if="tile.hint" class="truncate text-[10px] font-[500] text-ink-subtle">{{ tile.hint }}</p>
    </li>
  </ul>
</template>
