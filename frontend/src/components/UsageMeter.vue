<script setup lang="ts">
import { computed } from "vue";
import { severityOf } from "@/theme/brands";
import { useI18n } from "@/composables/useI18n";
import { useResetCountdown } from "@/composables/useResetCountdown";
import { clampPercent, SEVERITY_COLOR } from "@/utils/quota";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";

const { remaining, label, resetsAt } = defineProps<{
  /** Verbleibendes Kontingent in Prozent. */
  remaining: number;
  label: string;
  resetsAt: string | null;
}>();

const { t } = useI18n();
const { countdown, resetDate } = useResetCountdown(() => resetsAt);

/**
 * Gefüllt heißt *verfügbar* – wie die große Zahl der Kachel. Sonst wächst
 * der Balken in die eine Richtung und die Zahl daneben in die andere.
 */
const value = computed(() => Math.round(clampPercent(remaining)));
const severity = computed(() => severityOf(value.value));

// Claude liefert für ein unberührtes Fenster keinen Reset: Es startet erst
// mit der nächsten Nachricht.
const resetText = computed(() =>
  !resetsAt && remaining >= 100
    ? t("provider.resetIdle")
    : t("provider.resetIn", { time: countdown.value }),
);
const ariaValue = computed(() => t("provider.freeAria", { value: value.value }));
</script>

<template>
  <div>
    <div
      class="mb-[5px] flex justify-between gap-2 text-[12px] font-[400] whitespace-nowrap text-ink-muted tabular-nums"
    >
      <Tooltip>
        <TooltipTrigger as-child>
          <span class="min-w-0 truncate" tabindex="0">
            <b class="font-[600] text-ink">{{ label }}</b> · {{ resetText }}
          </span>
        </TooltipTrigger>
        <TooltipContent side="top">{{
          resetDate
            ? t("provider.resetAt", { date: resetDate })
            : t("provider.resetIdleHint")
        }}</TooltipContent>
      </Tooltip>
      <span class="shrink-0">{{ t("provider.percent", { value }) }}</span>
    </div>

    <div
      class="h-2 overflow-hidden rounded-full bg-white/10"
      role="meter"
      :aria-label="`${label}: ${ariaValue}`"
      aria-valuemin="0"
      aria-valuemax="100"
      :aria-valuenow="value"
      :aria-valuetext="`${ariaValue}, ${t(`provider.status.${severity}`)}`"
    >
      <!-- Full-width bar slid left instead of scaled: keeps the round cap
           undistorted and only animates transform. -->
      <div
        class="h-full rounded-full bg-[linear-gradient(90deg,color-mix(in_oklch,var(--bar)_78%,white),var(--bar))] shadow-[0_0_10px_color-mix(in_srgb,var(--bar)_50%,transparent)] transition-transform duration-300 ease-out"
        :style="{
          '--bar': SEVERITY_COLOR[severity],
          transform: `translateX(${value - 100}%)`,
        }"
      />
    </div>
  </div>
</template>
