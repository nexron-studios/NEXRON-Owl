import type { MediaSession } from '@/api/types'

/**
 * Where the track is at `nowMs`. Windows only reports the position now and
 * then, so while playing it runs on from the last report, capped at the
 * track's end.
 */
export const positionAt = (session: MediaSession, nowMs: number): number | null => {
  const { position_seconds: position, duration_seconds: duration } = session
  if (position === null) return null
  if (session.status !== 'playing' || !session.position_updated_at) return position
  const elapsed = Math.max(0, (nowMs - Date.parse(session.position_updated_at)) / 1000)
  const running = position + elapsed
  return duration === null ? running : Math.min(running, duration)
}

/** `3:07`; past an hour `1:03:07`. */
export const formatTrackTime = (seconds: number): string => {
  const whole = Math.max(0, Math.floor(seconds))
  const hours = Math.floor(whole / 3600)
  const minutes = Math.floor((whole % 3600) / 60)
  const rest = String(whole % 60).padStart(2, '0')
  return hours ? `${hours}:${String(minutes).padStart(2, '0')}:${rest}` : `${minutes}:${rest}`
}
