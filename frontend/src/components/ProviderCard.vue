<script setup lang="ts">
import { computed } from "vue";
import { useNow } from "@vueuse/core";
import { CircleAlert, Lock, ScrollText, TriangleAlert } from "@lucide/vue";
import ProviderMark from "@/components/ProviderMark.vue";
import ProviderMascot from "@/components/ProviderMascot.vue";
import UsageMeter from "@/components/UsageMeter.vue";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { useI18n } from "@/composables/useI18n";
import { brandOf, severityOf } from "@/theme/brands";
import type { Severity } from "@/theme/brands";
import {
  isAuthStatus,
  orderedWindows,
  primaryWindow,
  roundedPercent,
  quotaBadge,
  relativeAge,
  tierLabel,
  windowLabel,
} from "@/utils/quota";
import type { QuotaBadge } from "@/utils/quota";
import type { ProviderUsage } from "@/api/types";

const {
  provider,
  tone = 0,
  backendDown = false,
} = defineProps<{
  provider: ProviderUsage;
  /** Zweiter und weiterer Login desselben Anbieters bekommt einen eigenen Akzent. */
  tone?: number;
  /** Das Frontend erreicht sein Backend nicht – der Begleiter zeigt es mit. */
  backendDown?: boolean;
}>();

const BADGE_CLASS: Record<QuotaBadge, string> = {
  live: "bg-glass-strong text-ink",
  stale: "bg-glass-strong text-ink-muted",
  critical: "bg-crit/14 text-crit",
  signedOut: "bg-crit/14 text-crit",
};

const FIGURE_CLASS: Record<Severity, string> = {
  ok: "text-ink",
  warning: "text-warn",
  critical: "text-crit",
};

const { language, locale, t } = useI18n();
const clock = useNow({ interval: 60_000 });

const toneStyle = computed(() => ({
  "--tone": brandOf(provider.id, tone).accent,
}));
const primary = computed(() => primaryWindow(provider));
const meters = computed(() => orderedWindows(provider));
const remaining = computed(() =>
  roundedPercent(primary.value?.remaining_percent ?? 0),
);
const severity = computed(() => severityOf(remaining.value));
const badge = computed(() => quotaBadge(provider, backendDown));
const plan = computed(() => tierLabel(provider));
const isHeld = computed(() => provider.stale || backendDown);
const isSignedOut = computed(() => isAuthStatus(provider.status));

const age = computed(() =>
  relativeAge(provider.fetched_at, clock.value, locale.value, t("provider.justNow")),
);
const updatedAt = computed(() =>
  new Intl.DateTimeFormat(locale.value, {
    year: "numeric",
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(provider.fetched_at)),
);

// Bei gehaltenen Werten steht in `status` noch der letzte gute Abruf – der
// Grund für den Aussetzer hängt an `warning_status`.
const failure = computed(() => {
  if (provider.warning_status && provider.warning_status !== "ok") {
    return provider.warning_status;
  }
  return provider.status === "ok" ? undefined : provider.status;
});
const footReason = computed(() =>
  failure.value
    ? t(`provider.errorShort.${failure.value}`)
    : t("provider.fetchFailed"),
);
const footHint = computed(() =>
  failure.value ? t(`provider.error.${failure.value}`) : t("provider.fetchFailed"),
);

const messageTitle = computed(() => {
  const status = provider.status;
  return status === "ok"
    ? t("provider.noQuota")
    : t(`provider.errorShort.${status}`);
});

const messageText = computed(() => {
  const status = provider.status;
  if (isSignedOut.value && provider.account) {
    return t("provider.signInHint", { name: provider.account.name });
  }
  return status === "ok"
    ? t("provider.noData")
    : t(`provider.error.${status}`);
});
</script>

<template>
  <article
    class="glass @container relative isolate flex h-full min-h-0 min-w-0 flex-col overflow-hidden px-[18px] pt-4 pb-3.5 font-[400] text-ink"
    :style="toneStyle"
  >
    <span
      class="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(90%_70%_at_0%_0%,color-mix(in_srgb,var(--tone)_36%,transparent),transparent_70%)] opacity-55"
      aria-hidden="true"
    />

    <header class="flex items-center gap-2.5">
      <ProviderMark :provider="provider.id" :size="30" class="shrink-0 rounded-[9px]" />
      <div class="min-w-0">
        <h2 class="text-[15px] leading-[1.2] font-[600]">{{ provider.name }}</h2>
        <!-- Der Login steht neben dem Plan: Bei zwei Claude-Kacheln ist er
             der einzige Unterschied im Kopf. -->
        <p class="mt-0.5 flex min-w-0 items-center gap-1.5 text-[12px] text-ink-muted">
          <span
            v-if="plan"
            class="shrink-0 rounded-full border border-glass-edge bg-glass-strong px-[7px] py-0.5 text-[11px] font-[600] tracking-[0.05em] text-ink uppercase"
            >{{ plan }}</span
          >
          <span v-if="provider.account" class="truncate">{{ provider.account.name }}</span>
        </p>
      </div>
      <span
        v-if="badge"
        class="ml-auto inline-flex shrink-0 items-center gap-[5px] rounded-full px-[9px] py-[5px] text-[11px] font-[600] tracking-[0.08em] whitespace-nowrap uppercase"
        :class="BADGE_CLASS[badge]"
      >
        <span
          v-if="badge === 'live'"
          class="size-1.5 rounded-full bg-ok shadow-[0_0_6px_var(--color-ok)]"
          aria-hidden="true"
        />
        {{ t(`provider.badge.${badge}`) }}
      </span>
    </header>

    <div class="mt-4 grid min-h-0 flex-1 grid-cols-[1fr_auto] gap-1.5">
      <div
        v-if="primary"
        class="flex min-w-0 flex-col justify-between gap-2.5"
        :class="{ 'opacity-75': isHeld }"
      >
        <!-- Die Knappheit färbt Zahl und Wort; jeder Balken sagt sie
             Screenreadern zusätzlich als Text. -->
        <p class="flex items-baseline gap-2">
          <span
            class="text-[40px] leading-[0.95] font-[650] tracking-[-0.05em] tabular-nums"
            :class="FIGURE_CLASS[severity]"
            >{{ remaining
            }}<small class="ml-0.5 text-[18px] font-[500] tracking-normal text-ink-muted"
              >%</small
            ></span
          >
          <span
            class="text-[12px] font-[500]"
            :class="severity === 'ok' ? 'text-ink-muted' : FIGURE_CLASS[severity]"
            >{{
              severity === "ok"
                ? t("provider.free")
                : t(`provider.status.${severity}`)
            }}</span
          >
        </p>
        <div class="grid gap-[9px]">
          <UsageMeter
            v-for="window in meters"
            :key="window.key"
            :remaining="window.remaining_percent"
            :label="windowLabel(window, language)"
            :resets-at="window.resets_at"
          />
        </div>
      </div>

      <!-- Ohne Zahlen sagt die Kachel, was los ist und was als Nächstes hilft. -->
      <div v-else class="grid min-w-0 content-start gap-1.5">
        <div
          class="flex items-center gap-2 text-[15px] font-[600]"
          :class="isSignedOut ? 'text-crit' : 'text-warn'"
        >
          <span
            class="grid size-8 shrink-0 place-items-center rounded-[10px]"
            :class="isSignedOut ? 'bg-crit/14' : 'bg-warn/14'"
          >
            <component
              :is="isSignedOut ? Lock : CircleAlert"
              class="size-[18px]"
              aria-hidden="true"
            />
          </span>
          {{ messageTitle }}
        </div>
        <p class="text-[12px] leading-[1.45] text-ink-muted">{{ messageText }}</p>
      </div>

      <!-- Rein schmückend: Was der Clip andeutet, steht ohnehin als Text da.
           Auf schmalen Kacheln (drei Logins) weicht er den Reset-Zeiten. -->
      <div class="-mt-2.5 -mr-2.5 -mb-2 hidden size-[104px] shrink-0 self-end @2xs:block">
        <ProviderMascot
          :provider="provider"
          :backend-down="backendDown"
          :force-clip="
            primary
              ? undefined
              : provider.id === 'codex'
                ? 'cloudling-error.mp4'
                : 'clawd-error.mp4'
          "
        />
      </div>
    </div>

    <footer
      class="mt-3 flex justify-between gap-2 text-[11px] whitespace-nowrap text-ink-subtle"
    >
      <Tooltip>
        <TooltipTrigger as-child>
          <span class="truncate" tabindex="0">{{ age }}</span>
        </TooltipTrigger>
        <TooltipContent side="top">{{
          t("provider.updatedExact", { time: updatedAt })
        }}</TooltipContent>
      </Tooltip>
      <!-- Das Alter steht schon links – hier zählt der Grund. -->
      <Tooltip v-if="provider.stale">
        <TooltipTrigger as-child>
          <span
            class="inline-flex min-w-0 items-center gap-[5px] font-[500] text-warn"
            tabindex="0"
          >
            <TriangleAlert class="size-3 shrink-0" aria-hidden="true" />
            <span class="truncate">{{ footReason }}</span>
          </span>
        </TooltipTrigger>
        <TooltipContent side="top" class="max-w-80">{{
          t("provider.staleTitle", { relative: age, reason: footHint })
        }}</TooltipContent>
      </Tooltip>
      <Tooltip v-else-if="provider.source === 'logs'">
        <TooltipTrigger as-child>
          <span class="inline-flex min-w-0 items-center gap-[5px] font-[500]" tabindex="0">
            <ScrollText class="size-3 shrink-0" aria-hidden="true" />
            <span class="truncate">{{ t("provider.fromLogsShort") }}</span>
          </span>
        </TooltipTrigger>
        <TooltipContent side="top" class="max-w-80">{{
          t("provider.fromLogs")
        }}</TooltipContent>
      </Tooltip>
    </footer>
  </article>
</template>
