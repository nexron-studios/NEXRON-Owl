import { computed, onScopeDispose, ref, shallowRef } from "vue";
import { useIntervalFn, useNow } from "@vueuse/core";
import { api } from "@/api/client";
import type { BatteryResponse } from "@/api/types";
import { airpodsViewOf } from "@/utils/batteries";

/** The backend only reads its own state; a pod taken out of the case shows within this. */
const POLL_INTERVAL_MS = 5_000;
/** One failed read is a hiccup; this many in a row mean the backend is gone. */
const MAX_FAILED_POLLS = 2;

export const batteryStateList = ["loading", "unavailable", "ready"] as const;
export type BatteryState = (typeof batteryStateList)[number];

/** AirPods and iPhone battery, read by the own backend over Windows Bluetooth. */
export const useBatteries = () => {
  const batteries = shallowRef<BatteryResponse>();
  const isLoaded = ref(false);
  const now = useNow({ interval: POLL_INTERVAL_MS });
  let failedPolls = 0;
  let controller: AbortController | undefined;

  const state = computed<BatteryState>(() => {
    if (batteries.value) return "ready";
    return isLoaded.value ? "unavailable" : "loading";
  });
  const airpodsView = computed(() =>
    batteries.value
      ? airpodsViewOf(batteries.value.airpods, now.value.getTime())
      : undefined,
  );

  const load = async () => {
    if (controller) return;
    controller = new AbortController();
    try {
      batteries.value = await api.batteries(controller.signal);
      failedPolls = 0;
      isLoaded.value = true;
    } catch (error) {
      if (error instanceof DOMException && error.name === "AbortError") return;
      console.warn("batteries.load_failed", { error });
      failedPolls += 1;
      if (failedPolls < MAX_FAILED_POLLS) return;
      batteries.value = undefined;
      isLoaded.value = true;
    } finally {
      controller = undefined;
    }
  };

  useIntervalFn(load, POLL_INTERVAL_MS, { immediateCallback: true });
  onScopeDispose(() => controller?.abort());

  return { batteries, state, airpodsView };
};
