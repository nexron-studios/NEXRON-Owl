<script setup lang="ts">
import { computed, onActivated, ref, watch } from 'vue'
import LogsProjectList from '@/components/logs/LogsProjectList.vue'
import LogsRhythmCard from '@/components/logs/LogsRhythmCard.vue'
import LogsRhythmCardSkeleton from '@/components/logs/LogsRhythmCardSkeleton.vue'
import LogsStatTiles from '@/components/logs/LogsStatTiles.vue'
import LogsStatTilesSkeleton from '@/components/logs/LogsStatTilesSkeleton.vue'
import TouchSegmented from '@/components/TouchSegmented.vue'
import { useLogSummary } from '@/composables/useLogSummary'
import { useSettings } from '@/composables/useSettings'
import { useI18n } from '@/composables/useI18n'
import type { LogGroupBy } from '@/api/types'

// Der Segmented Control arbeitet mit `string | number`; die Verengung auf
// LogGroupBy passiert beim Laden.
const groupBy = ref<string>('project')

const { settings } = useSettings()
const { t } = useI18n()
const { summary, loading, error, load } = useLogSummary()

const groups = computed<Array<{ value: LogGroupBy; label: string }>>(() => [
  { value: 'project', label: t('logs.project') },
  { value: 'model', label: t('logs.model') },
  { value: 'day', label: t('logs.day') },
])

const dayOptions = computed(() => [
  { value: 7, label: `7 ${t('unit.dayShort')}` },
  { value: 30, label: `30 ${t('unit.dayShort')}` },
  { value: 90, label: `90 ${t('unit.dayShort')}` },
])

// A failed first load has nothing to show beside the error, so the list takes the row.
const showsErrorOnly = computed(() => Boolean(error.value) && !summary.value)
// A new range or grouping keeps the old numbers visible, dimmed, until the new ones land.
const dimmed = computed(() => [
  'transition-opacity duration-150',
  { 'opacity-55': loading.value && summary.value },
])

const reload = () => void load(settings.value.logDays, groupBy.value as LogGroupBy)

watch([groupBy, () => settings.value.logDays], reload)

// Kept alive between views: every return refreshes in the background, the old numbers stay dimmed meanwhile.
onActivated(reload)
</script>

<template>
  <main class="flex min-h-0 flex-1 flex-col gap-3">
    <div class="grid shrink-0 grid-cols-[1.4fr_1fr] gap-3">
      <TouchSegmented v-model="groupBy" :label="t('logs.grouping')" :options="groups" />
      <TouchSegmented v-model="settings.logDays" :label="t('logs.range')" :options="dayOptions" />
    </div>

    <template v-if="!showsErrorOnly">
      <LogsStatTiles v-if="summary" :summary :class="dimmed" />
      <LogsStatTilesSkeleton v-else />
    </template>

    <!-- The grid on the left at a fixed width, the breakdown takes the rest:
         the cells are square and do not grow, the bars gain from every pixel. -->
    <div
      class="grid min-h-0 flex-1 gap-3"
      :class="showsErrorOnly ? 'grid-cols-1' : 'grid-cols-[minmax(19rem,23rem)_1fr]'"
    >
      <template v-if="!showsErrorOnly">
        <LogsRhythmCard v-if="summary" :summary :class="dimmed" />
        <LogsRhythmCardSkeleton v-else />
      </template>
      <LogsProjectList :summary :error :loading :class="dimmed" @retry="reload" />
    </div>
  </main>
</template>
