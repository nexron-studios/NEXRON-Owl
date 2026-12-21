import type { DeviceBattery } from '@/api/types'

/** At or below this a level turns red and the footer says to charge. */
export const LOW_BATTERY_PERCENT = 20

export const isLow = (percent: number): boolean => percent <= LOW_BATTERY_PERCENT

const isIphone = (device: DeviceBattery): boolean => /iphone/i.test(device.name)

/** The iPhone first; a renamed phone or another device still shows, under its own name. */
export const phoneOf = (
  devices: DeviceBattery[],
): { percent: number; label?: string } | undefined => {
  const device = devices.find(isIphone) ?? devices[0]
  if (!device) return undefined
  return { percent: device.percent, label: isIphone(device) ? undefined : device.name }
}
