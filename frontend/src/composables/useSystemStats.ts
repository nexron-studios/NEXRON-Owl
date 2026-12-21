import { onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'
import { useIntervalFn } from '@vueuse/core'
import { api } from '@/api/client'
import type { SystemStats } from '@/api/types'

/** Fast enough that a load spike shows while it happens, slow enough for psutil. */
const POLL_INTERVAL_MS = 3_000

/**
 * CPU, GPU and RAM of this PC, read by the own backend.
 *
 * A failed read keeps the last values; `isUnavailable` only turns true when
 * there never were any, so the panel can show its error state.
 */
export const useSystemStats = () => {
  const stats = shallowRef<SystemStats>()
  const isLoaded = ref(false)
  const isUnavailable = ref(false)
  let controller: AbortController | undefined

  const load = async () => {
    controller?.abort()
    controller = new AbortController()
    try {
      stats.value = await api.system(controller.signal)
      isUnavailable.value = false
    } catch (error) {
      if (error instanceof DOMException && error.name === 'AbortError') return
      isUnavailable.value = !stats.value
      console.warn('system_stats.load_failed', { error })
    } finally {
      isLoaded.value = true
    }
  }

  const { pause, resume } = useIntervalFn(load, POLL_INTERVAL_MS, { immediate: false })

  onMounted(() => {
    void load()
    resume()
  })

  onBeforeUnmount(() => {
    pause()
    controller?.abort()
  })

  return { stats, isLoaded, isUnavailable }
}
