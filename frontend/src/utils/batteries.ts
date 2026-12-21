import type { DeviceBattery } from '@/api/types'

/** At or below this a level turns red and the footer says to charge. */
export const LOW_BATTERY_PERCENT = 20

export const isLow = (percent: number): boolean => percent <= LOW_BATTERY_PERCENT

/**
 * The iPhone among the devices Windows reports a battery for. Matched by name,
 * so a keyboard or mouse never passes for it.
 */
export const phoneOf = (devices: DeviceBattery[]): DeviceBattery | undefined =>
  devices.find((device) => /iphone/i.test(device.name))
