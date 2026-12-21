<script setup lang="ts">
import { computed } from 'vue'
import { useNow } from '@vueuse/core'
import { ChartColumn, LayoutGrid, RefreshCw, Settings, type LucideIcon } from '@lucide/vue'
import ServiceStatusBadge from '@/components/ServiceStatusBadge.vue'
import { Tooltip, TooltipContent, TooltipTrigger } from '@/components/ui/tooltip'
import { useI18n } from '@/composables/useI18n'
import { isAuthStatus, primaryWindow, relativeAge, roundedPercent } from '@/utils/quota'
import { isDisrupted } from '@/utils/serviceStatus'
import type { ProviderUsage, ServiceStatus } from '@/api/types'
import codexMark from '@/assets/logos/codex-mark.png'
import nexronLogo from '@/assets/logos/nexron_logo.svg'
import owlLogo from '@/assets/logos/owl.svg'

export type ViewId = 'dashboard' | 'logs' | 'settings'

const { view, codex, serviceStatuses } = defineProps<{
  view: ViewId
  loading: boolean
  demo: boolean
  serviceStatuses: ServiceStatus[]
  /** Codex is only a line up here; its quota no longer gets a card. */
  codex?: ProviderUsage
  backendError?: string
}>()

defineEmits<{ navigate: [ViewId]; refresh: [] }>()

/** Tab width plus the 2 px gap, the distance the active marker travels per tab. */
const TAB_STEP_PX = 46

const now = useNow({ interval: 60_000 })
const { locale, t } = useI18n()

const tabs = computed<Array<{ id: ViewId; label: string; icon: LucideIcon }>>(() => [
  { id: 'dashboard', label: t('nav.dashboard'), icon: LayoutGrid },
  { id: 'logs', label: t('nav.logs'), icon: ChartColumn },
  { id: 'settings', label: t('nav.settings'), icon: Settings },
])

const activeIndex = computed(() => tabs.value.findIndex((tab) => tab.id === view))

const claudeStatus = computed(() => serviceStatuses.find((status) => status.provider === 'claude'))
// Codex has no card of its own, so its status only takes room up here while it is disrupted.
const codexDisruption = computed(() =>
  serviceStatuses.find((status) => status.provider === 'codex' && isDisrupted(status)),
)

const codexLine = computed(() => {
  if (!codex) return undefined
  if (isAuthStatus(codex.status)) return t('header.codexSignedOut')
  const primary = primaryWindow(codex)
  return primary
    ? t('header.codexLine', { value: roundedPercent(primary.remaining_percent) })
    : t('header.codexNoData')
})

const codexAgeShort = computed(() =>
  codex ? relativeAge(codex.fetched_at, now.value, locale.value, t('provider.justNow')) : '',
)
// A fresh value keeps its age in the tooltip, so the pill stays the size of its neighbours.
const codexAge = computed(() => t('header.codexAge', { age: codexAgeShort.value }))
</script>

<template>
  <header class="flex h-[38px] min-w-0 items-center gap-2.5">
    <div class="mr-1.5 flex flex-none items-center gap-2.5">
      <img :src="nexronLogo" class="h-5 w-auto" alt="NEXRON Studios" />
      <span class="h-4 w-px bg-glass-edge" aria-hidden="true" />
      <span class="flex items-center gap-[7px] text-[15px] font-[600] text-ink">
        <img :src="owlLogo" class="h-3.5 w-auto" alt="" aria-hidden="true" />
        Owl
      </span>
    </div>

    <!-- Offline replaces every status: the one thing that matters then, with the way out. -->
    <button
      v-if="backendError"
      type="button"
      class="glass flex h-8 min-w-0 items-center gap-2 rounded-full! border-crit/40! bg-crit/14! px-[13px] text-[12px] font-[500] text-ink-muted transition-transform duration-[120ms] ease-out touch-manipulation active:scale-[0.97]"
      @click="$emit('refresh')"
    >
      <span class="size-[7px] flex-none rounded-full bg-crit shadow-[0_0_8px_var(--color-crit)]" aria-hidden="true" />
      <b class="font-[600] text-ink">{{ backendError }}</b>
      <span class="truncate">{{ t('header.retry') }}</span>
    </button>

    <template v-else>
      <ServiceStatusBadge v-if="claudeStatus" :status="claudeStatus" />
      <ServiceStatusBadge v-if="codexDisruption" :status="codexDisruption" />
      <Tooltip v-if="codexLine">
        <TooltipTrigger as-child>
          <span
            class="glass flex h-8 min-w-0 items-center gap-2 rounded-full! px-[13px] text-[12px] font-[500] whitespace-nowrap text-ink-muted"
            tabindex="0"
            :aria-label="`Codex ${codexLine}, ${codexAge}`"
          >
            <img :src="codexMark" class="-mr-0.5 size-4 rounded-[5px]" alt="" aria-hidden="true" />
            <b class="font-[600] text-ink">Codex</b>
            <span class="truncate tabular-nums">{{ codexLine }}</span>
            <!-- Touch has no hover: an outdated value says so in the pill itself. -->
            <span v-if="codex?.stale" class="truncate text-warn">{{ codexAgeShort }}</span>
          </span>
        </TooltipTrigger>
        <TooltipContent side="bottom">{{ codexAge }}</TooltipContent>
      </Tooltip>
      <span
        v-if="demo"
        class="glass flex h-8 items-center rounded-full! border-warn/35! px-[13px] text-[12px] font-[600] text-warn"
      >
        {{ t('header.demo') }}
      </span>
    </template>

    <nav class="glass relative ml-auto flex h-[38px] flex-none gap-0.5 rounded-full! p-[3px]">
      <span
        v-if="activeIndex >= 0"
        class="absolute top-[3px] left-[3px] h-8 w-11 rounded-full bg-glass-strong shadow-[inset_0_1px_0_var(--color-glass-shine)] transition-transform duration-[250ms] ease-out-quart"
        :style="{ transform: `translateX(${activeIndex * TAB_STEP_PX}px)` }"
        aria-hidden="true"
      />
      <Tooltip v-for="tab in tabs" :key="tab.id">
        <TooltipTrigger as-child>
          <button
            type="button"
            class="relative grid h-8 w-11 place-items-center rounded-full transition-[color,transform] duration-[120ms] ease-out touch-manipulation active:scale-[0.97]"
            :class="view === tab.id ? 'text-ink' : 'text-ink-muted'"
            :aria-label="tab.label"
            :aria-current="view === tab.id ? 'page' : undefined"
            @click="$emit('navigate', tab.id)"
          >
            <component :is="tab.icon" class="size-[18px]" aria-hidden="true" />
          </button>
        </TooltipTrigger>
        <TooltipContent side="bottom">{{ tab.label }}</TooltipContent>
      </Tooltip>
      <Tooltip>
        <TooltipTrigger as-child>
          <button
            type="button"
            class="grid h-8 w-11 place-items-center rounded-full text-ink-muted transition-transform duration-[120ms] ease-out touch-manipulation active:scale-[0.97] disabled:opacity-50"
            :disabled="loading"
            :aria-label="t('nav.refresh')"
            :aria-busy="loading"
            @click="$emit('refresh')"
          >
            <RefreshCw class="size-[18px]" :class="{ 'animate-spin': loading }" aria-hidden="true" />
          </button>
        </TooltipTrigger>
        <TooltipContent side="bottom">{{ t('nav.refresh') }}</TooltipContent>
      </Tooltip>
    </nav>
  </header>
</template>
