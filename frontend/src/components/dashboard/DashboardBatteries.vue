<script setup lang="ts">
import { computed } from "vue";
import {
  BatteryWarning,
  Bluetooth,
  BluetoothOff,
  KeyRound,
  Unplug,
} from "@lucide/vue";
import airpodLeft from "@/assets/devices/airpod-left-turn.webp";
import airpodRight from "@/assets/devices/airpod-right-turn.webp";
import airpodsCase from "@/assets/devices/airpods-case-turn.webp";
import iphone from "@/assets/devices/iphone-turn.webp";
import BatteryDevice from "@/components/dashboard/BatteryDevice.vue";
import { useBatteries } from "@/composables/useBatteries";
import { useI18n } from "@/composables/useI18n";
import type { BatteryLevel } from "@/api/types";
import { isLow, phoneOf, type AirPodsView } from "@/utils/batteries";

type HintView = Exclude<AirPodsView, "pods" | "away"> | "offline";

const HINT_ICON = {
  waiting: Bluetooth,
  missing_keys: KeyRound,
  invalid_config: BatteryWarning,
  unavailable: BluetoothOff,
  unsupported: BluetoothOff,
  offline: Unplug,
} satisfies Record<HintView, unknown>;

const { t } = useI18n();
const { batteries, state, airpodsView } = useBatteries();

const airpods = computed(() => batteries.value?.airpods);
const phone = computed(() => phoneOf(batteries.value?.devices ?? []));
const pods = computed(() => [
  {
    key: "left",
    level: airpods.value?.left,
    sprite: airpodLeft,
    label: t("batteries.left"),
  },
  {
    key: "right",
    level: airpods.value?.right,
    sprite: airpodRight,
    label: t("batteries.right"),
  },
  {
    key: "case",
    level: airpods.value?.case,
    sprite: airpodsCase,
    label: t("batteries.case"),
  },
]);
const hint = computed<HintView | undefined>(() => {
  if (state.value === "unavailable") return "offline";
  const view = airpodsView.value;
  return view === "pods" || view === "away" ? undefined : view;
});
const isLowPod = computed(() =>
  [airpods.value?.left, airpods.value?.right].some(
    (level) => level && isLow(level.percent),
  ),
);
const footer = computed(() => {
  if (airpodsView.value === "pods")
    return t(isLowPod.value ? "batteries.chargeSoon" : "batteries.connected");
  return phone.value ? t("batteries.phoneOnly") : "";
});

const percentOf = (level: BatteryLevel | null | undefined): string =>
  level ? `${level.percent} %` : "–";
</script>

<template>
  <section
    class="glass relative isolate flex h-full min-h-0 flex-col overflow-hidden px-4 pt-4 pb-3.5"
    :aria-label="t('batteries.title')"
    :aria-busy="state === 'loading'"
  >
    <div
      class="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(90%_70%_at_0%_0%,color-mix(in_srgb,var(--color-ice)_22%,transparent),transparent_70%)] opacity-50"
      aria-hidden="true"
    />
    <h2 class="text-[15px] leading-[1.2] font-[600] text-ink">
      {{ t("batteries.title") }}
    </h2>

    <div
      v-if="state === 'loading'"
      class="flex flex-1 items-center justify-between"
    >
      <span
        v-for="index in 4"
        :key="index"
        class="skeleton h-[84px] w-14 rounded-[28px]"
      />
    </div>

    <div
      v-else
      class="flex flex-1 animate-in items-center justify-between duration-150 fade-in ease-out"
    >
      <template v-if="airpodsView === 'pods'">
        <BatteryDevice
          v-for="pod in pods"
          :key="pod.key"
          :percent="pod.level?.percent"
          :is-charging="pod.level?.is_charging"
          :sprite="pod.sprite"
          :label="pod.label"
        />
      </template>
      <div
        v-else-if="airpodsView === 'away'"
        class="max-w-[150px] text-[12px] leading-[1.45] text-ink-muted"
      >
        <p class="mb-0.5 text-[14px] font-[600] text-ink">
          {{ t("batteries.away.title") }}
        </p>
        <p>
          {{
            t("batteries.away.text", {
              left: percentOf(airpods?.left),
              right: percentOf(airpods?.right),
              case: percentOf(airpods?.case),
            })
          }}
        </p>
      </div>
      <div
        v-else-if="hint"
        class="flex max-w-[160px] flex-col gap-1.5 text-[12px] leading-[1.45] text-ink-muted"
      >
        <span
          class="grid size-8 place-items-center rounded-[10px] bg-glass-strong"
        >
          <component
            :is="HINT_ICON[hint]"
            class="size-[18px] text-ink-muted"
            aria-hidden="true"
          />
        </span>
        <p class="text-[14px] font-[600] text-ink">
          {{ t(`batteries.${hint}.title`) }}
        </p>
        <p>{{ t(`batteries.${hint}.text`) }}</p>
      </div>

      <span
        class="mt-[18px] mb-[26px] w-px self-stretch bg-white/10"
        aria-hidden="true"
      />
      <BatteryDevice
        :percent="phone?.percent"
        :sprite="iphone"
        :label="t('batteries.phone')"
      />
    </div>

    <footer
      class="mt-1 flex min-h-[15px] justify-between gap-2 text-[11px] whitespace-nowrap text-ink-subtle"
    >
      <span class="truncate">{{ footer }}</span>
      <span
        v-if="airpodsView === 'pods' && airpods?.case?.is_charging"
        class="text-ok"
      >
        {{ t("batteries.caseCharging") }}
      </span>
    </footer>
  </section>
</template>
