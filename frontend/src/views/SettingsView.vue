<script setup lang="ts">
import { computed, ref } from 'vue'
import SettingsProviderVisibility from '@/components/SettingsProviderVisibility.vue'
import TouchSegmented from '@/components/TouchSegmented.vue'
import TouchToggle from '@/components/TouchToggle.vue'
import { useSettings, windowSizeList } from '@/composables/useSettings'
import { isDesktopShell } from '@/composables/useDesktopWindow'
import { useI18n } from '@/composables/useI18n'
import type { HealthResponse, ProviderUsage } from '@/api/types'
import {
  Check,
  Clock,
  DatabaseZap,
  Globe,
  Info,
  Lock,
  MonitorCog,
  Package,
  RotateCcw,
  ServerCog,
  ShieldCheck,
  TriangleAlert,
  X,
  type LucideIcon,
} from '@lucide/vue'

const props = defineProps<{
  health?: HealthResponse
  /** Alle Kacheln, auch ausgeblendete – für die Sichtbarkeits-Schalter. */
  providers: ProviderUsage[]
}>()
const emit = defineEmits<{ changed: [] }>()

const { settings, resetSettings } = useSettings()
const { language, locale, t } = useI18n()

type Section = 'anzeige' | 'daten' | 'dienst'
const section = ref<Section>('anzeige')

const sections = computed<
  Array<{ id: Section; label: string; hint: string; icon: LucideIcon }>
>(() => [
  {
    id: 'anzeige',
    label: t('settings.section.display'),
    hint: t('settings.section.displayHint'),
    icon: MonitorCog,
  },
  {
    id: 'daten',
    label: t('settings.section.data'),
    hint: t('settings.section.dataHint'),
    icon: DatabaseZap,
  },
  {
    id: 'dienst',
    label: t('settings.section.service'),
    hint: t('settings.section.serviceHint'),
    icon: ServerCog,
  },
])

const INTERVALS = [
  { value: 30, label: '30 s' },
  { value: 60, label: '1 min' },
  { value: 300, label: '5 min' },
  { value: 900, label: '15 min' },
]

const LANGUAGES = [
  { value: 'de', label: 'DE' },
  { value: 'en', label: 'EN' },
]

const windowSizes = computed(() =>
  windowSizeList.map((value) => ({
    value,
    label: t(`settings.windowSize.${value}`),
  })),
)

const windowSizeHint = computed(() =>
  isDesktopShell()
    ? t('settings.windowSizeHint')
    : t('settings.windowSizeBrowserHint'),
)

const sourceLabel = (key: string) => {
  const labels: Record<string, string> = {
    claude_credentials: 'Claude · Credentials',
    claude_logs: `Claude · ${language.value === 'en' ? 'session logs' : 'Sitzungslogs'}`,
    codex_credentials: 'Codex · auth.json',
    codex_logs: 'Codex · Rollout-Logs',
  }
  return labels[key] ?? key
}

const resetPending = ref(false)

const handleReset = () => {
  if (!resetPending.value) {
    resetPending.value = true
    return
  }
  resetSettings()
  resetPending.value = false
  emit('changed')
}

const lastPoll = computed(() => {
  const value = props.health?.last_poll_at
  if (!value) return t('settings.never')
  return new Intl.DateTimeFormat(locale.value, {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  }).format(new Date(value))
})

// Offen im Netz oder nur lokal ist der einzige Fakt hier mit Tragweite,
// deshalb wechseln Symbol und Farbe mit.
const facts = computed(() => {
  const isOpen = props.health?.loopback_only === false
  return [
    { label: t('settings.lastPoll'), value: lastPoll.value, icon: Clock, isWarning: false },
    {
      label: t('settings.backend'),
      value: props.health ? `v${props.health.version}` : t('settings.unreachable'),
      icon: Package,
      isWarning: false,
    },
    {
      label: t('settings.binding'),
      value: isOpen ? t('settings.network') : t('settings.localhost'),
      icon: isOpen ? Globe : Lock,
      isWarning: isOpen,
    },
  ]
})
</script>

<template>
  <main class="grid min-h-0 flex-1 grid-cols-[13.5rem_minmax(0,1fr)] gap-3">
    <!-- Vertikale Leiste statt Tab-Reihe: Auf 1024 × 600 bleibt so rechts
         voller Platz für die Bedienelemente, ohne dass gescrollt wird. -->
    <nav class="flex flex-col gap-2" :aria-label="t('settings.aria')">
      <button
        v-for="entry in sections"
        :key="entry.id"
        type="button"
        class="glass flex min-h-14 items-center gap-3 rounded-[var(--radius-inner)]! px-3.5 py-2.5 text-left transition-[background-color,color,transform] duration-[120ms] ease-out touch-manipulation active:scale-[0.97]"
        :class="section === entry.id ? 'bg-glass-strong! text-ink' : 'text-ink-muted'"
        :aria-current="section === entry.id ? 'true' : undefined"
        @click="section = entry.id"
      >
        <component :is="entry.icon" class="size-[18px] flex-none" aria-hidden="true" />
        <span class="flex min-w-0 flex-col gap-0.5">
          <span class="text-[14px] font-[600]">{{ entry.label }}</span>
          <span class="text-[11px] font-[500] text-ink-muted">{{ entry.hint }}</span>
        </span>
      </button>

      <button
        type="button"
        class="glass mt-auto flex min-h-14 items-center gap-3 rounded-[var(--radius-inner)]! border-crit/30! px-3.5 py-2.5 text-left transition-[background-color,color,transform] duration-[120ms] ease-out touch-manipulation active:scale-[0.97]"
        :class="resetPending ? 'bg-crit/16! text-crit' : 'text-ink-muted'"
        @click="handleReset"
        @blur="resetPending = false"
      >
        <RotateCcw class="size-[18px] flex-none" aria-hidden="true" />
        <span class="flex min-w-0 flex-col gap-0.5">
          <span class="text-[14px] font-[600]">{{ resetPending ? t('settings.confirm') : t('settings.reset') }}</span>
          <span class="text-[11px] font-[500] text-ink-muted">{{ t('settings.localOnly') }}</span>
        </span>
      </button>
    </nav>

    <section
      :key="section"
      class="glass grid animate-in content-start gap-x-4 gap-y-3 overflow-y-auto px-4 py-4 duration-150 fade-in grid-cols-2"
    >
      <template v-if="section === 'anzeige'">
        <div class="flex min-w-0 flex-col gap-2.5">
          <TouchToggle
            v-model="settings.nightMode"
            :label="t('settings.night')"
            :hint="t('settings.nightHint')"
          />
          <TouchToggle
            v-model="settings.showWeather"
            :label="t('settings.weather')"
            :hint="t('settings.weatherHint')"
          />
          <TouchToggle
            v-model="settings.showServiceStatus"
            :label="t('settings.serviceStatus')"
            :hint="t('settings.serviceStatusHint')"
          />
          <TouchSegmented
            v-model="settings.language"
            :label="t('settings.language')"
            :options="LANGUAGES"
          />
          <TouchSegmented
            v-model="settings.windowSize"
            :label="t('settings.windowSize')"
            :options="windowSizes"
          />
          <p class="flex gap-2 text-[12px] leading-[1.4] font-[500] text-ink-muted">
            <Info class="mt-0.5 size-3.5 flex-none" aria-hidden="true" />
            <span>{{ windowSizeHint }}</span>
          </p>
        </div>

        <SettingsProviderVisibility :providers="providers" />
      </template>

      <template v-else-if="section === 'daten'">
        <div class="flex min-w-0 flex-col gap-2.5">
          <TouchToggle
            v-model="settings.autoRefresh"
            :label="t('settings.auto')"
            :hint="t('settings.autoHint')"
          />
          <TouchSegmented
            v-model="settings.refreshIntervalSeconds"
            :label="t('settings.interval')"
            :options="INTERVALS"
          />
        </div>
      </template>

      <template v-else>
        <div class="flex min-w-0 flex-col gap-2.5">
          <p class="text-[11px] font-[600] tracking-[0.02em] text-ink-muted uppercase">{{ t('settings.sources') }}</p>
          <ul class="grid gap-2">
            <li
              v-for="(available, key) in health?.sources ?? {}"
              :key="key"
              class="flex items-center gap-2.5 rounded-[var(--radius-inner)] border border-glass-edge bg-glass px-3.5 py-2.5 text-[13px] font-[600] text-ink"
            >
              <span
                class="grid size-[18px] flex-none place-items-center rounded-full"
                :class="available ? 'bg-ok/18 text-ok' : 'bg-crit/18 text-crit'"
                aria-hidden="true"
              >
                <component :is="available ? Check : X" class="size-3" :stroke-width="3" />
              </span>
              {{ sourceLabel(key) }}
              <span class="ml-auto text-[12px] font-[500] text-ink-muted">
                {{ available ? t('settings.present') : t('settings.missing') }}
              </span>
            </li>
          </ul>
        </div>

        <div class="flex min-w-0 flex-col gap-2.5">
          <dl class="grid">
            <div
              v-for="fact in facts"
              :key="fact.label"
              class="flex items-center justify-between gap-3 border-b border-glass-edge py-2.5 last:border-b-0"
            >
              <dt class="flex items-center gap-2 text-[12px] font-[500] text-ink-muted">
                <component :is="fact.icon" class="size-3.5 flex-none" aria-hidden="true" />{{ fact.label }}
              </dt>
              <dd class="text-[13px] font-[600] tabular-nums" :class="fact.isWarning ? 'text-warn' : 'text-ink'">
                {{ fact.value }}
              </dd>
            </div>
          </dl>

          <p v-if="health?.last_poll_error" class="flex gap-2 text-[12px] leading-[1.4] font-[500] text-warn">
            <TriangleAlert class="mt-0.5 size-3.5 flex-none" aria-hidden="true" />
            <span>{{ health.last_poll_error }}</span>
          </p>
          <p class="flex gap-2 text-[12px] leading-[1.4] font-[500] text-ink-muted">
            <ShieldCheck class="mt-0.5 size-3.5 flex-none" aria-hidden="true" />
            <span>{{ t('settings.tokenNote') }}</span>
          </p>
        </div>
      </template>
    </section>
  </main>
</template>
