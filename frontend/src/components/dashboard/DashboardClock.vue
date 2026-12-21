<script setup lang="ts">
import { computed } from 'vue'
import { useNow } from '@vueuse/core'
import WeatherBadge from '@/components/WeatherBadge.vue'
import { useI18n } from '@/composables/useI18n'
import { useWeather } from '@/composables/useWeather'

const { isOffline } = defineProps<{ isOffline: boolean }>()

// The clock comes from the device, so it keeps running when the backend is gone.
const now = useNow({ interval: 1000 })
const { locale } = useI18n()
const { weather } = useWeather()

const parts = computed(() =>
  new Intl.DateTimeFormat(locale.value, { hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
    .formatToParts(now.value)
    .filter((part) => part.type === 'hour' || part.type === 'minute')
    .map((part) => part.value),
)

const date = computed(() =>
  new Intl.DateTimeFormat(locale.value, { weekday: 'long', day: 'numeric', month: 'long' }).format(
    now.value,
  ),
)
</script>

<template>
  <section class="flex min-w-0 flex-col justify-center px-1.5">
    <time
      class="block text-[104px] leading-[0.92] font-[250] tracking-[-0.05em] text-ink tabular-nums"
      :datetime="now.toISOString()"
    >
      {{ parts[0] }}<span class="opacity-50">:</span>{{ parts[1] }}
    </time>
    <p class="mt-3 text-[18px] font-[500] text-ink-muted">{{ date }}</p>
    <WeatherBadge v-if="weather && !isOffline" class="mt-[18px]" :report="weather" />
  </section>
</template>
