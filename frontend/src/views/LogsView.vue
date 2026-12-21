<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import LogsProjectList from '@/components/logs/LogsProjectList.vue'
import LogsRhythmCard from '@/components/logs/LogsRhythmCard.vue'
import LogsStatTiles from '@/components/logs/LogsStatTiles.vue'
import TouchSegmented from '@/components/TouchSegmented.vue'
import { useLogSummary } from '@/composables/useLogSummary'
import { useSettings } from '@/composables/useSettings'
import { useI18n } from '@/composables/useI18n'
import type { LogGroupBy } from '@/api/types'

// Der Segmented Control arbeitet mit `string | number`; die Verengung auf
// LogGroupBy passiert beim Laden.
const groupBy = ref<string>('project')

const { settings } = useSettings()
const { locale, t } = useI18n()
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

const compact = computed(
  () => new Intl.NumberFormat(locale.value, { notation: 'compact', maximumFractionDigits: 1 }),
)
const decimal = computed(() => new Intl.NumberFormat(locale.value, { maximumFractionDigits: 1 }))

const reload = () => void load(settings.value.logDays, groupBy.value as LogGroupBy)

watch([groupBy, () => settings.value.logDays], reload)

onMounted(reload)
</script>

<template>
  <main class="flex min-h-0 flex-1 flex-col gap-3">
    <div class="grid shrink-0 grid-cols-[1.4fr_1fr] gap-3">
      <TouchSegmented v-model="groupBy" :label="t('logs.grouping')" :options="groups" />
      <TouchSegmented v-model="settings.logDays" :label="t('logs.range')" :options="dayOptions" />
    </div>

    <LogsStatTiles v-if="summary" :summary :compact :decimal />

    <!-- Das Raster links in fester Breite, die Aufschlüsselung nimmt den Rest:
         Die Zellen sind quadratisch und wachsen nicht mit, die Balken
         profitieren von jedem Pixel mehr. Ohne Kennzahlen (Ladezustand,
         Fehler) fällt die linke Spalte weg – sonst stünde die Liste in einer
         23-rem-Rinne neben leerer Fläche. -->
    <div
      class="grid min-h-0 flex-1 gap-3"
      :class="summary ? 'grid-cols-[minmax(19rem,23rem)_1fr]' : 'grid-cols-1'"
    >
      <LogsRhythmCard v-if="summary" :summary :compact :decimal />
      <LogsProjectList :summary :loading :error :compact />
    </div>
  </main>
</template>
