<script setup lang="ts">
import { computed } from 'vue'
import { useNow } from '@vueuse/core'
import WeatherBadge from '@/components/WeatherBadge.vue'
import { useI18n } from '@/composables/useI18n'
import { useSettings } from '@/composables/useSettings'
import { useWeather } from '@/composables/useWeather'

const { isOffline } = defineProps<{ isOffline: boolean }>()

// The clock comes from the device, so it keeps running when the backend is gone.
const now = useNow({ interval: 1000 })
const { locale } = useI18n()
const { weather, loaded } = useWeather()
const { settings } = useSettings()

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
      class="block font-clock text-[118px] leading-[0.86] font-[800] whitespace-nowrap text-ink"
      :datetime="now.toISOString()"
    >
      <!-- The clock face has no tabular figures, so every digit gets the width
           of the widest one and the time does not jump each minute. -->
      <template v-for="(part, index) in parts" :key="index">
        <span v-if="index" class="opacity-50">:</span>
        <span v-for="(digit, slot) in part" :key="slot" class="inline-block w-[0.48em] text-center">{{
          digit
        }}</span>
      </template>
    </time>
    <p class="mt-3 text-[18px] font-[500] text-ink-muted">{{ date }}</p>
    <WeatherBadge
      v-if="weather && !isOffline"
      class="mt-[18px] animate-in duration-150 ease-out fade-in"
      :report="weather"
    />
    <!-- Same shape as the badge, so the clock does not jump when the weather lands. -->
    <div
      v-else-if="settings.showWeather && !loaded && !isOffline"
      class="mt-[18px] flex items-center gap-3.5"
      aria-hidden="true"
    >
      <span class="skeleton size-11 rounded-full" />
      <span class="skeleton h-8 w-14" />
      <span class="grid gap-1.5">
        <span class="skeleton h-3.5 w-28" />
        <span class="skeleton h-3 w-24" />
      </span>
    </div>
  </section>
</template>
