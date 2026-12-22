<script setup lang="ts">
import { computed } from 'vue'
import { ChartColumn, LayoutGrid, RefreshCw, Settings, type LucideIcon } from '@lucide/vue'
import ServiceStatusBadge from '@/components/ServiceStatusBadge.vue'
import { Tooltip, TooltipContent, TooltipTrigger } from '@/components/ui/tooltip'
import { useI18n } from '@/composables/useI18n'
import { useSettings } from '@/composables/useSettings'
import type { ServiceStatus } from '@/api/types'
import nexronLogo from '@/assets/logos/nexron_logo.svg'
import owlLogo from '@/assets/logos/owl.svg'

export type ViewId = 'dashboard' | 'logs' | 'settings'

const { view } = defineProps<{
  view: ViewId
  loading: boolean
  demo: boolean
  /** Claude and Codex only show whether they have issues right now, no quota. */
  /** Undefined while the first answer is still on its way. */
  serviceStatuses?: ServiceStatus[]
  backendError?: string
}>()

defineEmits<{ navigate: [ViewId]; refresh: [] }>()

/** Tab width plus the 2 px gap, the distance the active marker travels per tab. */
const TAB_STEP_PX = 46

const { t } = useI18n()
const { settings } = useSettings()

/** One placeholder pill per shown provider while the statuses load. */
const serviceStatusSlots = computed(
  () => Object.values(settings.value.enabledProviders).filter(Boolean).length,
)

const tabs = computed<Array<{ id: ViewId; label: string; icon: LucideIcon }>>(() => [
  { id: 'dashboard', label: t('nav.dashboard'), icon: LayoutGrid },
  { id: 'logs', label: t('nav.logs'), icon: ChartColumn },
  { id: 'settings', label: t('nav.settings'), icon: Settings },
])

const activeIndex = computed(() => tabs.value.findIndex((tab) => tab.id === view))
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
      class="glass motion-press motion-shake relative flex h-8 min-w-0 items-center gap-2 rounded-full! border-crit/40! bg-crit/14! px-[13px] text-[12px] font-[500] text-ink-muted touch-manipulation after:absolute after:inset-x-0 after:-inset-y-1.5 after:content-['']"
      @click="$emit('refresh')"
    >
      <span class="size-[7px] flex-none rounded-full bg-crit shadow-[0_0_8px_var(--color-crit)]" aria-hidden="true" />
      <b class="font-[600] text-ink">{{ backendError }}</b>
      <span class="truncate">{{ t('header.retry') }}</span>
    </button>

    <template v-else>
      <template v-if="!serviceStatuses">
        <span
          v-for="index in serviceStatusSlots"
          :key="index"
          class="skeleton h-8 w-[104px] rounded-full!"
          aria-hidden="true"
        />
      </template>
      <template v-else>
        <ServiceStatusBadge v-for="status in serviceStatuses" :key="status.provider" :status />
      </template>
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
            class="motion-press relative grid h-8 w-11 place-items-center rounded-full touch-manipulation after:absolute after:inset-x-0 after:-inset-y-1.5 after:content-['']"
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
            class="motion-press relative grid h-8 w-11 place-items-center rounded-full text-ink-muted touch-manipulation disabled:opacity-50 after:absolute after:inset-x-0 after:-inset-y-1.5 after:content-['']"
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
