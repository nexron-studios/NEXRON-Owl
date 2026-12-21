import type { AirPodsReading, DeviceBattery } from "@/api/types";

/** At or below this a level turns red and the footer says to charge. */
export const LOW_BATTERY_PERCENT = 20;
/** AirPods advertise several times a second; this long without one means they are in the closed case. */
export const AWAY_AFTER_MS = 2 * 60 * 1000;

/** What the AirPods half of the card shows instead of the three rings. */
export const airpodsViewList = [
  "pods",
  "away",
  "waiting",
  "missing_keys",
  "invalid_config",
  "unavailable",
  "unsupported",
] as const;
export type AirPodsView = (typeof airpodsViewList)[number];

export const airpodsViewOf = (
  reading: AirPodsReading,
  nowMs: number,
): AirPodsView => {
  if (reading.status !== "seen") return reading.status;
  if (!reading.last_seen_at) return "waiting";
  return nowMs - Date.parse(reading.last_seen_at) > AWAY_AFTER_MS
    ? "away"
    : "pods";
};

export const isLow = (percent: number): boolean =>
  percent <= LOW_BATTERY_PERCENT;

/** The phone Windows reports a battery for; other devices stay in the battery widget. */
export const phoneOf = (devices: DeviceBattery[]): DeviceBattery | undefined =>
  devices.find((device) => /iphone/i.test(device.name)) ?? devices[0];
