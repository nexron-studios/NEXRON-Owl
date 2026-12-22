<script setup lang="ts">
import { computed } from 'vue'
import ActivityHeatmap from '@/components/ActivityHeatmap.vue'
import { useI18n } from '@/composables/useI18n'
import { formatCompact, formatDecimal, totalOf } from '@/utils/tokens'
import type { LogSummary } from '@/api/types'
import { BookOpen, Database, Divide, Gauge } from '@lucide/vue'

/** Without a summary the card shows a skeleton of the grid and the facts. */
const { summary } = defineProps<{ summary?: LogSummary }>()

const FACT_COUNT = 3

const { language, locale, t } = useI18n()

/**
 * Der Spaßvergleich am Fuß: Millionen Token sagen niemandem etwas, „zweimal
 * die Britannica“ schon. Die Werte sind grobe Schätzungen und als solche
 * ausgewiesen – es geht um die Größenordnung, nicht um die Nachkommastelle.
 */
interface Work {
  tokens: number
  name: string
}

const works = computed<Work[]>(() => [
  { tokens: 25_000, name: language.value === 'en' ? 'The Little Prince' : 'Der kleine Prinz' },
  { tokens: 45_000, name: 'Faust I' },
  {
    tokens: 120_000,
    name:
      language.value === 'en'
        ? "Harry Potter and the Philosopher's Stone"
        : 'Harry Potter und der Stein der Weisen',
  },
  { tokens: 290_000, name: 'Moby-Dick' },
  {
    tokens: 750_000,
    name: language.value === 'en' ? 'The Lord of the Rings' : 'Der Herr der Ringe',
  },
  { tokens: 1_000_000, name: language.value === 'en' ? 'the Bible' : 'die Bibel' },
  {
    tokens: 1_500_000,
    name: language.value === 'en' ? 'the Harry Potter series' : 'die Harry-Potter-Reihe',
  },
  {
    tokens: 60_000_000,
    name: language.value === 'en' ? 'Encyclopædia Britannica' : 'die Encyclopædia Britannica',
  },
])

/**
 * Drei abgeleitete Werte, die in keiner Kachel stehen: Sie brauchen den
 * Vergleich zweier Zahlen, und genau der geht in einer Kachelreihe unter.
 */
const facts = computed(() => {
  if (!summary) return []
  const data = summary.insights
  const total = totalOf(summary.totals)
  const perSession = data.sessions ? data.messages / data.sessions : 0
  const perDay = data.active_days ? total / data.active_days : 0
  const cacheShare = total ? (summary.totals.cache_read_tokens / total) * 100 : 0

  return [
    {
      key: 'session',
      icon: Divide,
      label: t('logs.messagesPerSession'),
      value: formatDecimal(locale.value, perSession),
    },
    { key: 'day', icon: Gauge, label: t('logs.tokensPerDay'), value: formatCompact(locale.value, perDay) },
    {
      key: 'cache',
      icon: Database,
      label: t('logs.fromCache'),
      value: `${Math.round(cacheShare)} %`,
    },
  ]
})

const comparison = computed(() => {
  if (!summary) return null
  const total = totalOf(summary.totals)
  if (total <= 0) return null

  const work = [...works.value].reverse().find((entry) => total >= entry.tokens) ?? works.value[0]
  if (!work) return null
  const factor = total / work.tokens
  return t('logs.comparison', { factor: formatDecimal(locale.value, factor), work: work.name })
})
</script>

<template>
  <section v-if="!summary" class="glass flex min-h-0 flex-1 flex-col gap-2.5 px-4 pt-3.5 pb-3" aria-hidden="true">
    <span class="skeleton h-3.5 w-1/2" />
    <span class="skeleton h-[113px]" />
    <div v-for="index in FACT_COUNT" :key="index" class="flex justify-between border-t border-glass-edge py-2">
      <span class="skeleton h-3 w-2/5" />
      <span class="skeleton h-3 w-12" />
    </div>
  </section>
  <section v-else class="glass flex min-h-0 flex-1 animate-in flex-col gap-2.5 px-4 pt-3.5 pb-3 duration-150 fade-in">
    <ActivityHeatmap :cells="summary.insights.activity" />

    <dl class="m-0 grid">
      <div
        v-for="fact in facts"
        :key="fact.key"
        class="flex items-baseline justify-between gap-2 border-t border-glass-edge py-1.5"
      >
        <dt class="flex items-center gap-1.5 text-[12px] font-[500] text-ink-muted">
          <component :is="fact.icon" class="size-3.5 flex-none" aria-hidden="true" />
          {{ fact.label }}
        </dt>
        <dd class="m-0 text-[13px] font-[600] text-ink tabular-nums">{{ fact.value }}</dd>
      </div>
    </dl>

    <p
      v-if="comparison"
      class="mt-auto flex items-center gap-1.5 text-[11px] leading-[1.4] font-[500] text-ink-subtle"
      :title="t('logs.comparisonTitle')"
    >
      <BookOpen class="size-3.5 flex-none" aria-hidden="true" />
      <span>{{ comparison }}</span>
    </p>
  </section>
</template>
