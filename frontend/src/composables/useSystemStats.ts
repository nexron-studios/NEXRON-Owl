import { computed, onActivated, onDeactivated, onScopeDispose, ref, shallowRef } from 'vue'
import { useIntervalFn } from '@vueuse/core'
import { api } from '@/api/client'
import type { SystemStats } from '@/api/types'

/** Fast enough that a load spike shows while it happens, slow enough for psutil. */
const POLL_INTERVAL_MS = 3_000
/** One failed read is a hiccup; this many in a row mean the backend is gone. */
const MAX_FAILED_POLLS = 2

export const systemStateList = ['loading', 'unavailable', 'ready'] as const
export type SystemState = (typeof systemStateList)[number]

/**
 * CPU, GPU and RAM of this PC, read by the own backend. Repeated failed reads
 * drop the old values: load figures from a backend that is gone would be fiction.
 */
export const useSystemStats = () => {
  const stats = shallowRef<SystemStats>()
  const isLoaded = ref(false)
  let failedPolls = 0
  let controller: AbortController | undefined

  const state = computed<SystemState>(() => {
    if (stats.value) return 'ready'
    return isLoaded.value ? 'unavailable' : 'loading'
  })

  const load = async () => {
    // A slow read (nvidia-smi) finishes instead of being cut off by the next tick.
    if (controller) return
    controller = new AbortController()
    try {
      stats.value = await api.system(controller.signal)
      failedPolls = 0
      isLoaded.value = true
    } catch (error) {
      if (error instanceof DOMException && error.name === 'AbortError') return
      failedPolls += 1
      if (failedPolls >= MAX_FAILED_POLLS) stats.value = undefined
      isLoaded.value = true
      console.warn('system_stats.load_failed', { error })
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

  return { stats, state }
}
