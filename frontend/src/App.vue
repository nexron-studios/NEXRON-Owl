<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useEventListener } from '@vueuse/core'
import AmbientBackdrop from '@/components/AmbientBackdrop.vue'
import AppHeader from '@/components/AppHeader.vue'
import { TooltipProvider } from '@/components/ui/tooltip'
import type { ViewId } from '@/components/AppHeader.vue'
import { useCoverAmbient } from '@/composables/useCoverAmbient'
import { useDesktopWindow } from '@/composables/useDesktopWindow'
import { useMedia } from '@/composables/useMedia'
import { useServiceStatus } from '@/composables/useServiceStatus'
import { useSettings } from '@/composables/useSettings'
import { useUsage } from '@/composables/useUsage'
import { useUsageRefresh } from '@/composables/useUsageRefresh'
import { useUsageStream } from '@/composables/useUsageStream'
import DashboardView from '@/views/DashboardView.vue'
import LogsView from '@/views/LogsView.vue'
import SettingsView from '@/views/SettingsView.vue'

/** Until the first cover has loaded, the glow sits in the two Claude tones. */
const FALLBACK_AMBIENT = ['var(--color-blue)', 'var(--color-coral)'] as const

const { settings } = useSettings()
const { usage, health, providers, accountTones, isDemo, loading, backendError, backendHint, load, apply } =
  useUsage()
// Header and dashboard show the same state, one request for both.
const { serviceStatuses, isLoaded: isServiceStatusLoaded } = useServiceStatus()
const media = useMedia()
const { ambient } = useCoverAmbient()

useDesktopWindow()

/**
 * Die Ansicht hängt am URL-Hash, damit der Kiosk-Browser direkt auf einer
 * bestimmten Seite starten kann (`#verbrauch`, `#einstellungen`).
 */
const VIEW_HASHES: Record<ViewId, string> = {
  dashboard: '',
  logs: '#verbrauch',
  settings: '#einstellungen',
}

const viewFromHash = (): ViewId => {
  const hash = window.location.hash
  const found = (Object.keys(VIEW_HASHES) as ViewId[]).find((id) => VIEW_HASHES[id] === hash)
  return found ?? 'dashboard'
}

const view = ref<ViewId>(viewFromHash())

const claudeProviders = computed(() => providers.value.filter((provider) => provider.id === 'claude'))
/** Placeholder cards while the first fetch runs; most setups have one or two logins. */
const CLAUDE_PLACEHOLDER_SLOTS = 2
const claudeSlots = computed(() =>
  settings.value.enabledProviders.claude ? CLAUDE_PLACEHOLDER_SLOTS : 0,
)

/** One placeholder pill per visible provider while the first status request runs. */
const serviceStatusSlots = computed(
  () => Object.values(settings.value.enabledProviders).filter(Boolean).length,
)

const shellStyle = computed(() => ({
  '--ambient-1': ambient.value?.[0] ?? FALLBACK_AMBIENT[0],
  '--ambient-2': ambient.value?.[1] ?? FALLBACK_AMBIENT[1],
}))

const navigate = (next: ViewId) => {
  view.value = next
  const { pathname, search } = window.location
  window.history.replaceState(null, '', `${pathname}${search}${VIEW_HASHES[next]}`)
}

/** Der Aktualisieren-Knopf zwingt das Backend zu einem sofortigen Poll. */
const refreshNow = () => load({ refresh: true })

useEventListener(window, 'hashchange', () => {
  view.value = viewFromHash()
})

// Das Backend weiss selbst, wann sich etwas geaendert hat - vorher erfuhr die
// Oberflaeche davon erst beim naechsten Intervall.
useUsageStream(apply)

useUsageRefresh({
  autoRefresh: computed(() => settings.value.autoRefresh),
  intervalSeconds: computed(() => settings.value.refreshIntervalSeconds),
  refresh: () => load(),
  // Ein Reload der Oberflaeche soll denselben Effekt wie der sichtbare
  // Aktualisieren-Knopf haben, ohne die periodischen API-Polls zu verdoppeln.
  initialRefresh: refreshNow,
})

watch(
  () => settings.value.language,
  (language) => {
    document.documentElement.lang = language
  },
  { immediate: true },
)
</script>

<template>
  <TooltipProvider>
    <!-- `isolate`: the ambient glow sits at -z-10 inside the shell, not behind the page.
         The layout is drawn for the 1024 × 600 panel; a bigger window gets the same
         composition, centred and capped, instead of a player with an empty middle. -->
    <div
      class="isolate grid h-dvh grid-rows-[minmax(0,1fr)] place-items-center overflow-hidden text-ink"
      :class="{ 'brightness-[0.62] saturate-[0.9]': settings.nightMode }"
      :style="shellStyle"
    >
      <AmbientBackdrop :is-dimmed="media.state.value !== 'active'" />
      <div
        class="grid size-full max-h-[800px] max-w-[1280px] grid-rows-[38px_minmax(0,1fr)] gap-3 px-4 pt-3.5 pb-4"
      >

      <AppHeader
        :view="view"
        :loading="loading"
        :demo="isDemo"
        :service-statuses="serviceStatuses"
        :is-service-status-loaded="isServiceStatusLoaded"
        :service-status-slots="serviceStatusSlots"
        :backend-error="backendError"
        @navigate="navigate"
        @refresh="refreshNow"
      />

      <!-- Dashboard and usage keep their data while another view is open, so coming
           back shows the last numbers at once instead of skeletons and a refetch. -->
      <KeepAlive :include="['DashboardView', 'LogsView']">
      <DashboardView
        v-if="view === 'dashboard'"
        :providers="claudeProviders"
        :account-tones="accountTones"
        :backend-error="backendError"
        :backend-hint="backendHint"
        :loading="loading"
        :placeholder-count="claudeSlots"
      />
      <LogsView v-else-if="view === 'logs'" />
      <SettingsView v-else :health="health" :providers="usage?.providers ?? []" @changed="load" />
      </KeepAlive>
      </div>
    </div>
  </TooltipProvider>

  <!-- The mascot MP4s sit on black; this turns black into alpha. mix-blend-mode cannot
       reach through the cards' backdrop-filter, an SVG filter can. -->
  <svg class="absolute size-0" aria-hidden="true">
    <filter id="black-to-alpha" color-interpolation-filters="sRGB">
      <feColorMatrix type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  2.2 2.2 2.2 0 -0.08" />
    </filter>
  </svg>
</template>
