<script setup lang="ts">
import { computed } from 'vue'
import {
  Cloud,
  CloudDrizzle,
  CloudFog,
  CloudHail,
  CloudLightning,
  CloudMoon,
  CloudRain,
  CloudSnow,
  CloudSun,
  Cloudy,
  Moon,
  Sun,
  ThermometerSnowflake,
  type LucideIcon,
} from '@lucide/vue'
import type { WeatherReport } from '@/api/types'
import { useI18n } from '@/composables/useI18n'
import { formatTemperature, isIcy, weatherKind } from '@/utils/weather'
import type { WeatherKind } from '@/utils/weather'

const { report } = defineProps<{ report: WeatherReport }>()

const { locale, t } = useI18n()

// Tagsüber Sonne, nachts Mond – bei allem, was von der Bewölkung abhängt.
// Regen sieht nachts nicht anders aus, deshalb steht dort nur ein Symbol.
const DAY_ICONS: Record<WeatherKind, LucideIcon> = {
  clear: Sun,
  'mostly-clear': CloudSun,
  cloudy: CloudSun,
  overcast: Cloudy,
  fog: CloudFog,
  drizzle: CloudDrizzle,
  rain: CloudRain,
  freezing: CloudHail,
  snow: CloudSnow,
  thunder: CloudLightning,
  hail: CloudHail,
}

const NIGHT_ICONS: Partial<Record<WeatherKind, LucideIcon>> = {
  clear: Moon,
  'mostly-clear': CloudMoon,
  cloudy: CloudMoon,
  overcast: Cloud,
}

const kind = computed(() => weatherKind(report.weather_code))

const icy = computed(() => isIcy(report.weather_code, report.temperature))

const icon = computed<LucideIcon>(() => {
  if (!report.is_day) {
    const night = NIGHT_ICONS[kind.value]
    if (night) return night
  }
  return DAY_ICONS[kind.value]
})

const temperature = computed(() =>
  formatTemperature(locale.value, report.temperature),
)

const condition = computed(() => t(`weather.${kind.value}`))

const hasRange = computed(
  () => report.day_high !== null && report.day_low !== null,
)

const high = computed(() =>
  report.day_high === null
    ? ''
    : formatTemperature(locale.value, report.day_high),
)

const low = computed(() =>
  report.day_low === null ? '' : formatTemperature(locale.value, report.day_low),
)

const range = computed(() =>
  hasRange.value
    ? t('weather.range', { high: high.value, low: low.value })
    : '',
)

// Der Titel trägt, was auf der Kopfzeile keinen Platz hat: Lage, Spanne und
// die gefühlte Temperatur.
const title = computed(() => {
  const lines = [condition.value, range.value]
  if (report.feels_like !== null) {
    lines.push(
      t('weather.feelsLike', {
        value: formatTemperature(locale.value, report.feels_like),
      }),
    )
  }
  if (icy.value) lines.push(t('weather.icy'))
  return lines.filter(Boolean).join(' · ')
})

const details = computed(() => {
  const parts = hasRange.value ? [`↑ ${high.value} ↓ ${low.value}`] : []
  if (report.feels_like !== null) {
    parts.push(
      t('weather.feelsLike', { value: formatTemperature(locale.value, report.feels_like) }),
    )
  }
  return parts.join(' · ')
})
const label = computed(() =>
  report.place
    ? t('weather.aria', {
        condition: condition.value,
        place: report.place,
        temperature: temperature.value,
      })
    : t('weather.ariaNoPlace', {
        condition: condition.value,
        temperature: temperature.value,
      }),
)
</script>

<template>
  <div class="flex min-w-0 items-center gap-3.5" role="group" :aria-label="label">
    <component
      :is="icon"
      class="size-11 shrink-0"
      :class="icy ? 'text-ice' : 'text-ink-muted'"
      :stroke-width="1.6"
      aria-hidden="true"
    />
    <span class="text-[32px] leading-none font-[300] tracking-[-0.02em] text-ink tabular-nums">
      {{ temperature }}
    </span>
    <div class="min-w-0">
      <p class="truncate text-[14px] leading-tight font-[600] text-ink">
        {{ condition }}<template v-if="report.place"> · {{ report.place }}</template>
      </p>
      <!-- Ice is the one case where the weather asks for an action, so it
           replaces the range and carries an icon, not colour alone. -->
      <p
        v-if="icy"
        class="mt-1 flex items-center gap-1 text-[13px] leading-tight font-[600] text-ice"
      >
        <ThermometerSnowflake class="size-3.5" aria-hidden="true" />
        {{ t('weather.icy') }}
      </p>
      <p
        v-else-if="details"
        class="mt-1 truncate text-[13px] leading-tight font-[500] text-ink-muted tabular-nums"
      >
        {{ details }}
      </p>
    </div>
  </div>
</template>
