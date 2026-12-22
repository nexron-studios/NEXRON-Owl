import { onActivated, onDeactivated } from 'vue'
import { useIntervalFn } from '@vueuse/core'

/**
 * Polls `load` right away and then every `intervalMs`, but only while the view
 * is shown: a view kept alive behind another one stops polling and loads fresh
 * the moment it returns.
 */
export const usePollWhileShown = (load: () => unknown, intervalMs: number) => {
  const { pause, resume, isActive } = useIntervalFn(load, intervalMs, { immediateCallback: true })
  onDeactivated(pause)
  // Vue also calls this right after the first mount, when polling already runs.
  onActivated(() => {
    if (!isActive.value) resume()
  })
}
