import { computed, onActivated, onDeactivated, onScopeDispose, ref, shallowRef } from 'vue'
import { useIntervalFn } from '@vueuse/core'
import { api } from '@/api/client'
import type { BatteryResponse } from '@/api/types'

/** The backend only reads its own state; a pod taken out of the case shows within this. */
const POLL_INTERVAL_MS = 5_000
/** One failed read is a hiccup; this many in a row mean the backend is gone. */
const MAX_FAILED_POLLS = 2

export const batteryStateList = ['loading', 'unavailable', 'ready'] as const
export type BatteryState = (typeof batteryStateList)[number]

/** AirPods and iPhone battery, read by the own backend over Windows Bluetooth. */
export const useBatteries = () => {
  const batteries = shallowRef<BatteryResponse>()
  const isLoaded = ref(false)
  let failedPolls = 0
  let controller: AbortController | undefined

  const state = computed<BatteryState>(() => {
    if (batteries.value) return 'ready'
    return isLoaded.value ? 'unavailable' : 'loading'
  })

  const load = async () => {
    if (controller) return
    controller = new AbortController()
    try {
      batteries.value = await api.batteries(controller.signal)
      failedPolls = 0
      isLoaded.value = true
    } catch (error) {
      if (error instanceof DOMException && error.name === 'AbortError') return
      console.warn('batteries.load_failed', { error })
      failedPolls += 1
      if (failedPolls < MAX_FAILED_POLLS) return
      batteries.value = undefined
      isLoaded.value = true
    } finally {
      controller = undefined
    }
  }

  const { pause, resume, isActive } = useIntervalFn(load, POLL_INTERVAL_MS, { immediateCallback: true })
  // The dashboard stays alive behind other views: no polling while it is hidden,
  // a fresh value the moment it is shown again.
  onDeactivated(pause)
  onActivated(() => {
    if (!isActive.value) resume()
  })
  onScopeDispose(() => controller?.abort())

  return { batteries, state }
}
