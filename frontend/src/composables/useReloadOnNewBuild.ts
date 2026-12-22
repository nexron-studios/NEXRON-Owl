import { useIntervalFn } from '@vueuse/core'
import { buildAssetsOf } from '@/utils/buildAssets'

const POLL_INTERVAL_MS = 30_000

// Read before the app mounts: lazy chunks add their own links to the head, and a
// list that never matches index.html would reload forever.
const loaded = buildAssetsOf(document.head.innerHTML)

/**
 * Reloads the page once the backend serves a newer frontend build. The desktop
 * window and the kiosk stay open for days and would keep showing the old one.
 */
export const useReloadOnNewBuild = () => {
  if (!loaded) return

  let candidate = ''

  const check = async () => {
    let served = ''
    try {
      const response = await fetch('/', { cache: 'no-store' })
      if (response.ok) served = buildAssetsOf(await response.text())
    } catch {
      // Backend restarting: the usage poll already reports it, the next round asks again.
    }

    // Two rounds must agree. A reload in the middle of a build would load a page
    // whose bundle is not written yet, and an empty page never checks again.
    if (served && served !== loaded && served === candidate) {
      window.location.reload()
      return
    }
    candidate = served
  }

  useIntervalFn(check, POLL_INTERVAL_MS)
}
