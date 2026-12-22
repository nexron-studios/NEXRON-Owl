<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from '@/composables/useI18n'
import { brandOf } from '@/theme/brands'
import { modelLabel } from '@/theme/models'
import { formatCompact, totalOf } from '@/utils/tokens'
import type { LogSummary } from '@/api/types'
import { ChartBar, FileSearch, Inbox, TriangleAlert } from '@lucide/vue'

const { summary } = defineProps<{
  summary?: LogSummary
  error?: string
}>()

const { language, locale, t } = useI18n()

/** Rows the skeleton shows while the first summary loads, about one card full. */
const SKELETON_ROWS = 4

/** Balkenlänge relativ zur größten Gruppe – ein Vergleich, keine Skala. */
const maxTotal = computed(() =>
  Math.max(1, ...(summary?.buckets ?? []).map((bucket) => totalOf(bucket.totals))),
)
</script>

<template>
  <section class="glass flex min-h-0 flex-1 flex-col gap-3 px-4 pt-3.5">
    <header class="flex shrink-0 items-start justify-between gap-4">
      <div class="flex min-w-0 items-center gap-2.5">
        <span class="grid size-8 shrink-0 place-items-center rounded-[10px] bg-glass-strong">
          <ChartBar class="size-[18px] text-ink" aria-hidden="true" />
        </span>
        <div class="min-w-0">
          <h2 class="text-[15px] leading-[1.2] font-[600] text-ink">{{ t('logs.title') }}</h2>
          <p class="mt-0.5 text-[12px] font-[500] text-ink-muted">{{ t('logs.subtitle') }}</p>
        </div>
      </div>
      <p
        v-if="summary"
        class="flex shrink-0 items-center gap-1.5 text-[11px] font-[500] text-ink-subtle tabular-nums"
      >
        <FileSearch class="size-3 shrink-0" aria-hidden="true" />
        {{ t('logs.files', { count: summary.scanned_files, tokens: formatCompact(locale, totalOf(summary.totals)) }) }}
      </p>
    </header>

    <p v-if="error" class="flex items-center justify-center gap-2.5 py-6 text-[13px] font-[500] text-crit">
      <span class="grid size-8 shrink-0 place-items-center rounded-[10px] bg-crit/14">
        <TriangleAlert class="size-4" aria-hidden="true" />
      </span>
      {{ error }}
    </p>
    <p v-else-if="!summary" class="sr-only" role="status">{{ t('logs.loading') }}</p>
    <ul v-if="!error && !summary" class="grid content-start gap-3" aria-hidden="true">
      <li v-for="index in SKELETON_ROWS" :key="index" class="flex flex-col gap-1.5">
        <div class="flex justify-between">
          <span class="skeleton h-3.5 w-1/3" />
          <span class="skeleton h-3.5 w-14" />
        </div>
        <span class="skeleton h-2 rounded-full" />
        <span class="skeleton h-2.5 w-1/2" />
      </li>
    </ul>
    <p
      v-else-if="summary && !summary.buckets.length"
      class="flex items-center justify-center gap-2.5 py-6 text-[13px] font-[500] text-ink-muted"
    >
      <span class="grid size-8 shrink-0 place-items-center rounded-[10px] bg-glass-strong">
        <Inbox class="size-4" aria-hidden="true" />
      </span>
      {{ t('logs.empty') }}
    </p>

    <!-- Alle Gruppen, nicht nur die ersten paar: auf einem grossen Schirm ist
         der Platz da, und der Rest ist erscrollbar. Die letzte sichtbare Zeile
         blendet aus, statt hart abgeschnitten zu werden. -->
    <ul
      v-else-if="summary"
      class="-mr-2 grid min-h-0 flex-1 animate-in content-start gap-3 overflow-y-auto duration-150 fade-in overscroll-contain pr-2 pb-4 [mask-image:linear-gradient(to_bottom,black_calc(100%-1.4rem),transparent)]"
    >
      <li v-for="bucket in summary.buckets" :key="`${bucket.provider}-${bucket.key}`">
        <div class="flex items-baseline justify-between gap-3">
          <span
            class="flex min-w-0 items-center gap-2 truncate text-[13px] font-[600] text-ink"
            :title="bucket.label"
          >
            <span
              class="size-2 shrink-0 rounded-[2px]"
              :style="{ background: brandOf(bucket.provider).series }"
            />
            {{
              summary.group_by === 'model'
                ? modelLabel(bucket.label, language).toLocaleUpperCase()
                : bucket.label.toLocaleUpperCase()
            }}
          </span>
          <span class="text-[13px] font-[600] text-ink tabular-nums">{{
            formatCompact(locale, totalOf(bucket.totals))
          }}</span>
        </div>
        <div class="mt-1.5 h-2 overflow-hidden rounded-full bg-glass-strong">
          <div
            class="h-full rounded-full transition-[width] duration-300 ease-out-quart"
            :style="{
              width: `${(totalOf(bucket.totals) / maxTotal) * 100}%`,
              background: brandOf(bucket.provider).series,
            }"
          />
        </div>
        <p class="mt-1 text-[11px] font-[500] text-ink-muted">
          {{
            t('logs.rowMeta', {
              provider: brandOf(bucket.provider).short,
              messages: bucket.messages,
              cache: formatCompact(locale, bucket.totals.cache_read_tokens),
            })
          }}
        </p>
      </li>
    </ul>
  </section>
</template>
