<script setup lang="ts">
import { computed } from "vue";
import { RotateCcw } from "@lucide/vue";
import { severityOf } from "@/theme/brands";
import { useI18n } from "@/composables/useI18n";
import { useResetCountdown } from "@/composables/useResetCountdown";
import { roundedPercent, SEVERITY_COLOR } from "@/utils/quota";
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
const value = computed(() => roundedPercent(remaining));
const severity = computed(() => severityOf(value.value));

// Claude liefert für ein unberührtes Fenster keinen Reset: Es startet erst
// mit der nächsten Nachricht.
const isIdle = computed(() => !resetsAt && remaining >= 100);
const ariaValue = computed(() => t("provider.freeAria", { value: value.value }));
</script>

<template>
  <div>
    <div
      class="mb-[5px] flex items-baseline justify-between gap-2 text-[12px] font-[400] whitespace-nowrap text-ink-muted tabular-nums"
    >
      <Tooltip>
        <TooltipTrigger as-child>
          <span class="flex min-w-0 items-baseline gap-1.5" tabindex="0">
            <span class="truncate">{{ label }}</span>
            <span v-if="isIdle" class="shrink-0">{{ t("provider.resetIdle") }}</span>
            <template v-else>
              <RotateCcw class="size-3 shrink-0 self-center" aria-hidden="true" />
              <span class="sr-only">{{ t("provider.reset") }}</span>
              <b class="shrink-0 text-[18px] leading-[20px] font-[650] text-ink">
                <template v-for="part in countdown" :key="part.unit">
                  {{ part.value }} <small class="text-[12px] font-[500]">{{ part.unit }}</small>{{ " " }}
                </template>
              </b>
            </template>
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
