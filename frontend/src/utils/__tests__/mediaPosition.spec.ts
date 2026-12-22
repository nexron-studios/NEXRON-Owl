import { describe, expect, it } from 'vitest'
import type { MediaSession } from '@/api/types'
import { formatTrackTime, positionAt } from '../mediaPosition'

const REPORTED_AT = '2026-12-21T20:00:00.000Z'

const session = (overrides: Partial<MediaSession>): MediaSession => ({
  app_id: 'Spotify.exe',
  app_name: 'Spotify',
  title: 'Track',
  artist: 'Artist',
  album: null,
  status: 'playing',
  position_seconds: 60,
  duration_seconds: 200,
  position_updated_at: REPORTED_AT,
  shuffle: false,
  repeat: 'off',
  cover_version: null,
  ...overrides,
})

describe('positionAt', () => {
  it('should run on from the last report while playing', () => {
    expect(positionAt(session({}), Date.parse(REPORTED_AT) + 12_500)).toBe(72.5)
  })

  it('should stand still while paused', () => {
    expect(positionAt(session({ status: 'paused' }), Date.parse(REPORTED_AT) + 30_000)).toBe(60)
  })

  it('should stop at the end of the track', () => {
    expect(positionAt(session({}), Date.parse(REPORTED_AT) + 500_000)).toBe(200)
  })
})

describe('formatTrackTime', () => {
  it('should format minutes and hours', () => {
    expect(formatTrackTime(187)).toBe('3:07')
    expect(formatTrackTime(3787)).toBe('1:03:07')
  })
})
