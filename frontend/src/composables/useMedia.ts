import { computed, onScopeDispose, ref, shallowRef } from 'vue'
import { createSharedComposable, useIntervalFn } from '@vueuse/core'
import { api } from '@/api/client'
import type { MediaAction, MediaSession, RepeatMode } from '@/api/types'

/** The backend asks Windows on each call; skips by phone show up within this. */
const POLL_INTERVAL_MS = 2_000

export const mediaStateList = ['loading', 'unavailable', 'idle', 'active'] as const
export type MediaState = (typeof mediaStateList)[number]

/** The order Spotify's own repeat button cycles through. */
const NEXT_REPEAT: Record<RepeatMode, RepeatMode> = { off: 'all', all: 'one', one: 'off' }

const OPTIMISTIC: Partial<Record<MediaAction, (session: MediaSession) => MediaSession>> = {
  play_pause: (session) => ({
    ...session,
    status: session.status === 'playing' ? 'paused' : 'playing',
  }),
  toggle_shuffle: (session) => ({ ...session, shuffle: !session.shuffle }),
  cycle_repeat: (session) => ({ ...session, repeat: NEXT_REPEAT[session.repeat ?? 'off'] }),
}

/**
 * The track playing on this PC (Spotify or any app that reports to Windows'
 * media controls), read and steered through the own backend. Shared, so the
 * backdrop and the player read one poll.
 */
export const useMedia = createSharedComposable(() => {
  const session = shallowRef<MediaSession | null>(null)
  /** Shown in the empty state, so a pause still says what was on. */
  const lastSession = shallowRef<MediaSession | null>(null)
  const isLoaded = ref(false)
  const isUnavailable = ref(false)
  const pendingAction = ref<MediaAction>()
  let controller: AbortController | undefined

  const state = computed<MediaState>(() => {
    if (!isLoaded.value) return 'loading'
    if (isUnavailable.value) return 'unavailable'
    return session.value && session.value.status !== 'stopped' ? 'active' : 'idle'
  })

  const accept = (next: MediaSession | null) => {
    session.value = next
    if (next) lastSession.value = next
    isUnavailable.value = false
  }

  const load = async () => {
    if (pendingAction.value) return
    controller?.abort()
    controller = new AbortController()
    try {
      accept((await api.media(controller.signal)).session)
    } catch (error) {
      if (error instanceof DOMException && error.name === 'AbortError') return
      isUnavailable.value = true
      console.warn('media.load_failed', { error })
    } finally {
      isLoaded.value = true
    }
  }

  const control = async (action: MediaAction) => {
    const before = session.value
    if (!before || pendingAction.value) return
    controller?.abort()
    pendingAction.value = action
    session.value = OPTIMISTIC[action]?.(before) ?? before
    try {
      accept((await api.mediaControl(action)).session)
    } catch (error) {
      session.value = before
      console.warn('media.control_failed', { action, error })
    } finally {
      pendingAction.value = undefined
    }
  }

  useIntervalFn(load, POLL_INTERVAL_MS, { immediateCallback: true })
  onScopeDispose(() => controller?.abort())

  return { session, lastSession, state, pendingAction, control }
})
