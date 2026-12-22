<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from '@/composables/useI18n'
import { brandOf } from '@/theme/brands'
import { modelLabel } from '@/theme/models'
import { formatCompact, totalOf } from '@/utils/tokens'
import type { LogSummary } from '@/api/types'
import { ChartBar, FileSearch, Inbox, RotateCcw, TriangleAlert } from '@lucide/vue'

const { summary } = defineProps<{
  summary?: LogSummary
  error?: string
  loading?: boolean
}>()

defineEmits<{ retry: [] }>()

const { language, locale, t } = useI18n()

/** Rows the skeleton shows while the first summary loads, about one card full. */
const SKELETON_ROWS = 4

/** Bar length relative to the largest group: a comparison, not a scale. */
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

    <div
      v-if="error"
      class="motion-shake flex flex-1 flex-col items-center justify-center gap-2 pb-6 text-center"
      role="alert"
    >
      <span class="grid size-11 place-items-center rounded-[14px] bg-crit/14 text-crit">
        <TriangleAlert class="size-5" aria-hidden="true" />
      </span>
      <p class="mt-1 text-[14px] font-[600] text-ink">{{ t('logs.errorTitle') }}</p>
      <p class="max-w-80 text-[12px] font-[500] text-ink-muted">{{ error }}</p>
      <button
        type="button"
        class="motion-press mt-2 flex min-h-11 items-center gap-2 rounded-full bg-glass-strong px-4 text-[13px] font-[600] text-ink touch-manipulation disabled:opacity-55"
        :disabled="loading"
        :aria-busy="loading"
        @click="$emit('retry')"
      >
        <RotateCcw class="size-4" :class="{ 'animate-spin': loading }" aria-hidden="true" />
        {{ t('logs.retry') }}
      </button>
    </div>
    <template v-else-if="!summary">
      <p class="sr-only" role="status">{{ t('logs.loading') }}</p>
      <ul class="grid content-start gap-3" aria-hidden="true">
        <li v-for="index in SKELETON_ROWS" :key="index" class="flex flex-col gap-1.5">
          <div class="flex justify-between">
            <span class="skeleton h-3.5 w-1/3" />
            <span class="skeleton h-3.5 w-14" />
          </div>
          <span class="skeleton h-2 rounded-full" />
          <span class="skeleton h-2.5 w-1/2" />
        </li>
      </ul>
    </template>
    <div
      v-else-if="!summary.buckets.length"
      class="motion-fade-in flex flex-1 flex-col items-center justify-center gap-2 pb-6 text-center"
    >
      <span class="grid size-11 place-items-center rounded-[14px] bg-glass-strong text-ink-muted">
        <Inbox class="size-5" aria-hidden="true" />
      </span>
      <p class="mt-1 text-[14px] font-[600] text-ink">{{ t('logs.emptyTitle') }}</p>
      <p class="text-[12px] font-[500] text-ink-muted">{{ t('logs.empty') }}</p>
    </div>

    <!-- Every group, not just the first few: the rest scrolls, and the last
         visible row fades out instead of being cut off hard. -->
    <ul
      v-else
      class="-mr-2 grid min-h-0 flex-1 content-start gap-3 overflow-y-auto overscroll-contain pr-2 pb-4 [mask-image:linear-gradient(to_bottom,black_calc(100%-1.4rem),transparent)]"
    >
      <li
        v-for="(bucket, index) in summary.buckets"
        :key="`${bucket.provider}-${bucket.key}`"
        class="motion-stagger"
        :style="{ '--stagger-index': index }"
      >
        <div class="flex items-baseline justify-between gap-3">
          <span class="flex min-w-0 items-center gap-2 text-[13px] font-[600] text-ink">
            <span
              class="size-2 shrink-0 rounded-[2px]"
              :style="{ background: brandOf(bucket.provider).series }"
            />
            <span class="min-w-0 truncate">{{
              summary.group_by === 'model'
                ? modelLabel(bucket.label, language).toLocaleUpperCase()
                : bucket.label.toLocaleUpperCase()
            }}</span>
          </span>
          <span class="text-[13px] font-[600] text-ink tabular-nums">{{
            formatCompact(locale, totalOf(bucket.totals))
          }}</span>
        </div>
        <div class="mt-1.5 h-2 overflow-hidden rounded-full bg-glass-strong">
          <!-- Full width, slid in from the left: transform only, no layout per frame. -->
          <div
            class="h-full rounded-full transition-transform duration-300 ease-out-quart"
            :style="{
              transform: `translateX(${(totalOf(bucket.totals) / maxTotal) * 100 - 100}%)`,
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
