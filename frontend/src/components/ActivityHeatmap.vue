<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from '@/composables/useI18n'
import { formatCompact } from '@/utils/tokens'
import type { ActivityCell } from '@/api/types'
import { CalendarRange } from '@lucide/vue'

const { cells } = defineProps<{ cells: ActivityCell[] }>()

const { language, locale, t } = useI18n()

const weekdays = computed(() =>
  language.value === 'en'
    ? ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    : ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'],
)
/** Nur jede zweite Zeile wird beschriftet – sieben Kürzel wären eine Wand. */
const LABELLED = [0, 2, 4, 6]
const HOUR_TICKS = [0, 6, 12, 18]

/**
 * Sequenzielle Rampe, ein Ton in steigender Deckkraft: mehr Verbrauch ist
 * heller. Absichtlich Eis statt Koralle oder Blau – das Raster zeigt Menge
 * über alle Logins hinweg, nicht Identität.
 */
const RAMP = ['bg-ice/25', 'bg-ice/45', 'bg-ice/70', 'bg-ice/95']
const EMPTY = 'bg-glass-strong'

const byKey = computed(() => {
  const map = new Map<number, ActivityCell>()
  for (const cell of cells) map.set(cell.weekday * 24 + cell.hour, cell)
  return map
})

/**
 * Vierteilung über die belegten Zellen statt über den Höchstwert: Token je
 * Stunde streuen um Größenordnungen, eine lineare Teilung färbte fast alles
 * auf der untersten Stufe.
 */
const steps = computed(() => {
  const values = cells
    .map((cell) => cell.tokens)
    .filter((value) => value > 0)
    .sort((a, b) => a - b)
  if (!values.length) return []
  return [0.25, 0.5, 0.75].map(
    (quantile) => values[Math.floor((values.length - 1) * quantile)] ?? 0,
  )
})

const colorOf = (tokens: number) => {
  if (tokens <= 0) return EMPTY
  const level = steps.value.filter((step) => tokens > step).length
  return RAMP[level]
}

const rows = computed(() =>
  weekdays.value.map((label, weekday) => ({
    label,
    weekday,
    labelled: LABELLED.includes(weekday),
    cells: Array.from({ length: 24 }, (_, hour) => {
      const cell = byKey.value.get(weekday * 24 + hour)
      const tokens = cell?.tokens ?? 0
      return {
        hour,
        tokens,
        tone: colorOf(tokens),
        title: cell
          ? t('heat.cell', {
              day: label,
              hour,
              messages: cell.messages,
              tokens: formatCompact(locale.value, tokens),
            })
          : t('heat.emptyCell', { day: label, hour }),
      }
    }),
  })),
)

const busiest = computed(() =>
  cells.reduce<ActivityCell | null>(
    (best, cell) => (!best || cell.messages > best.messages ? cell : best),
    null,
  ),
)

const summary = computed(() =>
  busiest.value
    ? t('heat.summary', {
        day: weekdays.value[busiest.value.weekday] ?? '',
        hour: busiest.value.hour,
      })
    : t('heat.emptySummary'),
)
</script>

<template>
  <figure class="m-0 flex flex-col gap-1.5">
    <figcaption class="flex items-center justify-between gap-2">
      <span class="flex min-w-0 items-center gap-1.5 text-[12px] font-[600] whitespace-nowrap text-ink">
        <CalendarRange class="size-3.5 shrink-0 text-ink-muted" aria-hidden="true" />
        {{ t('heat.title') }}
      </span>
      <span class="flex shrink-0 items-center gap-0.5 text-[10px] font-[500] text-ink-subtle" aria-hidden="true">
        {{ t('heat.less') }}
        <i v-for="tone in RAMP" :key="tone" class="size-2 rounded-[2px]" :class="tone" />
        {{ t('heat.more') }}
      </span>
    </figcaption>

    <!-- Feste Spur für die Wochentage, danach 24 gleich breite Stunden; 2 px
         Fläche als Trenner, kein Rahmen um die Zellen. -->
    <div class="grid grid-cols-[1.1rem_repeat(24,1fr)] items-center gap-0.5" role="img" :aria-label="summary">
      <template v-for="row in rows" :key="row.weekday">
        <span
          class="pr-0.5 text-right text-[10px] leading-none font-[500] text-ink-subtle tabular-nums"
          aria-hidden="true"
        >
          {{ row.labelled ? row.label : '' }}
        </span>
        <span
          v-for="cell in row.cells"
          :key="cell.hour"
          class="aspect-square min-h-2 rounded-[2px]"
          :class="cell.tone"
          :title="cell.title"
        />
      </template>
    </div>

    <div
      class="grid grid-cols-[1.1rem_repeat(24,1fr)] items-center gap-0.5 text-[10px] font-[500] text-ink-subtle"
      aria-hidden="true"
    >
      <!-- Die Ticks sitzen auf derselben Spur wie die Zellen, sonst zeigt
           „12“ nicht auf die zwölfte Stunde. -->
      <span
        v-for="(hour, index) in HOUR_TICKS"
        :key="hour"
        class="tabular-nums"
        :style="{ gridColumn: `${2 + index * 6} / span 6` }"
      >
        {{ language === 'en' ? `${hour}:00` : `${hour} Uhr` }}
      </span>
    </div>
  </figure>
</template>
