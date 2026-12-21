import { computed, onScopeDispose, ref, shallowRef } from 'vue'
import { useIntervalFn } from '@vueuse/core'
import { api } from '@/api/client'
import type { SystemStats } from '@/api/types'

/** Fast enough that a load spike shows while it happens, slow enough for psutil. */
const POLL_INTERVAL_MS = 3_000

export const systemStateList = ['loading', 'unavailable', 'ready'] as const
export type SystemState = (typeof systemStateList)[number]

/**
 * CPU, GPU and RAM of this PC, read by the own backend. A failed read drops
 * the old values: load figures from a backend that is gone would be fiction.
 */
export const useSystemStats = () => {
  const stats = shallowRef<SystemStats>()
  const isLoaded = ref(false)
  let controller: AbortController | undefined

  const state = computed<SystemState>(() => {
    if (stats.value) return 'ready'
    return isLoaded.value ? 'unavailable' : 'loading'
  })

  const load = async () => {
    controller?.abort()
    controller = new AbortController()
    try {
      stats.value = await api.system(controller.signal)
    } catch (error) {
      if (error instanceof DOMException && error.name === 'AbortError') return
      stats.value = undefined
      console.warn('system_stats.load_failed', { error })
    } finally {
      isLoaded.value = true
    }
  }

  useIntervalFn(load, POLL_INTERVAL_MS, { immediateCallback: true })
  onScopeDispose(() => controller?.abort())

  return { stats, state }
}
