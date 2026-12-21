<script setup lang="ts">
import { CircleOff, Unplug } from "@lucide/vue";
import ProviderCard from "@/components/ProviderCard.vue";
import ProviderCardPlaceholder from "@/components/ProviderCardPlaceholder.vue";
import DashboardBatteries from "@/components/dashboard/DashboardBatteries.vue";
import DashboardClock from "@/components/dashboard/DashboardClock.vue";
import DashboardPlayer from "@/components/dashboard/DashboardPlayer.vue";
import DashboardSystem from "@/components/dashboard/DashboardSystem.vue";
import { useCoverAmbient } from "@/composables/useCoverAmbient";
import { useI18n } from "@/composables/useI18n";
import { useMedia } from "@/composables/useMedia";
import { scopeOf } from "@/utils/scope";
import type { ProviderUsage } from "@/api/types";

defineProps<{
  /** Claude logins only; Codex lives in the header. */
  providers: ProviderUsage[];
  /** `accountTonesOf` – welche Farbe ein Login trägt, nach `scopeKey`. */
  accountTones: Record<string, number>;
  backendError?: string;
  /** How to start the service, shown while it is unreachable. */
  backendHint?: string;
  loading?: boolean;
  placeholderCount: number;
}>();

const { t } = useI18n();
const media = useMedia();
const { coverSrc } = useCoverAmbient();
</script>

<template>
  <main class="grid min-h-0 grid-rows-[minmax(0,1fr)_244px] gap-3">
    <div class="grid min-h-0 grid-cols-[276px_172px_minmax(0,1fr)] gap-3">
      <DashboardClock :is-offline="Boolean(backendError)" />
      <DashboardSystem />
      <DashboardPlayer
        :session="media.session.value"
        :last-session="media.lastSession.value"
        :state="media.state.value"
        :pending-action="media.pendingAction.value"
        :cover-src="coverSrc"
        @control="media.control"
      />
    </div>

    <div class="grid min-h-0 grid-cols-[minmax(0,1fr)_290px] gap-3">
      <div
        v-if="providers.length"
        class="grid min-h-0 auto-cols-fr grid-flow-col gap-3"
        :aria-busy="loading"
      >
        <ProviderCard
          v-for="provider in providers"
          :key="scopeOf(provider)"
          :provider="provider"
          :tone="accountTones[scopeOf(provider)] ?? 0"
          :backend-down="Boolean(backendError)"
        />
      </div>
      <div
        v-else-if="loading && !backendError && placeholderCount"
        class="grid min-h-0 auto-cols-fr grid-flow-col gap-3"
        aria-busy="true"
        :aria-label="t('dashboard.loading')"
      >
        <ProviderCardPlaceholder
          v-for="index in placeholderCount"
          :key="index"
        />
      </div>
      <section v-else class="glass grid place-items-center p-6">
        <div class="flex flex-col items-center gap-2 text-center">
          <span
            class="mb-1 grid size-12 place-items-center rounded-inner bg-glass-strong"
          >
            <component
              :is="backendError ? Unplug : CircleOff"
              class="size-6 text-ink-muted"
              aria-hidden="true"
            />
          </span>
          <p class="text-[16px] font-[600] text-ink">
            {{
              backendError
                ? t("dashboard.waitingTitle")
                : t("dashboard.noProvidersTitle")
            }}
          </p>
          <p class="text-[13px] font-[500] text-ink-muted">
            {{
              backendError
                ? (backendHint ?? t("dashboard.waiting"))
                : t("dashboard.noProviders")
            }}
          </p>
        </div>
      </section>
      <DashboardBatteries />
    </div>
  </main>
</template>
