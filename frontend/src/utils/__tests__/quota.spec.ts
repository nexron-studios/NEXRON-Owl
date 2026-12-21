import { describe, expect, it } from 'vitest'
import type { ProviderUsage, UsageWindow } from '@/api/types'
import { quotaBadge, relativeAge, tierLabel, windowLabel } from '../quota'

const window = (overrides: Partial<UsageWindow> = {}): UsageWindow => ({
  key: 'five_hour',
  label: '5 Stunden',
  used_percent: 2,
  remaining_percent: 98,
  resets_at: null,
  window_minutes: 300,
  primary: true,
  ...overrides,
})

const provider = (overrides: Partial<ProviderUsage> = {}): ProviderUsage => ({
  id: 'claude',
  name: 'Claude Code',
  account: { id: 'a', name: 'gmail', email: null },
  plan: 'Pro',
  tier: 'pro',
  windows: [window()],
  source: 'api',
  status: 'ok',
  message: null,
  fetched_at: '2026-12-21T20:00:00.000Z',
  stale: false,
  warning: null,
  warning_status: null,
  retry_after_seconds: null,
  ...overrides,
})

describe('quotaBadge', () => {
  it('should show live for a fresh, healthy quota', () => {
    expect(quotaBadge(provider(), false)).toBe('live')
  })

  it('should not call 16 % critical', () => {
    expect(quotaBadge(provider({ windows: [window({ remaining_percent: 16 })] }), false)).toBe('live')
  })

  it('should call 15 % critical', () => {
    expect(quotaBadge(provider({ windows: [window({ remaining_percent: 15 })] }), false)).toBe('critical')
  })

  it('should call 15.4 % critical, like the rounded figure on the card', () => {
    expect(quotaBadge(provider({ windows: [window({ remaining_percent: 15.4 })] }), false)).toBe('critical')
  })

  it('should judge the primary window, not the lowest one', () => {
    const windows = [window({ remaining_percent: 80 }), window({ key: 'seven_day', primary: false, remaining_percent: 5 })]
    expect(quotaBadge(provider({ windows }), false)).toBe('live')
  })

  it('should mark held values as stale', () => {
    expect(quotaBadge(provider({ stale: true, warning_status: 'rate_limited' }), false)).toBe('stale')
  })

  it('should mark values as stale while the backend is down', () => {
    expect(quotaBadge(provider(), true)).toBe('stale')
  })

  it('should put signed out above critical when the held fetch failed on auth', () => {
    const held = provider({ stale: true, warning_status: 'auth_expired', windows: [window({ remaining_percent: 3 })] })
    expect(quotaBadge(held, false)).toBe('signedOut')
  })

  it('should show no badge for an error without values', () => {
    expect(quotaBadge(provider({ status: 'unreachable', windows: [] }), false)).toBeUndefined()
  })
})

describe('tierLabel', () => {
  it('should name the detected tier', () => {
    expect(tierLabel(provider({ tier: 'max20', plan: 'Max' }))).toBe('Max 20×')
  })

  it('should fall back to the plan text without a tier', () => {
    expect(tierLabel(provider({ tier: null, plan: 'Team' }))).toBe('Team')
  })
})

describe('windowLabel', () => {
  it('should shorten known windows in German', () => {
    expect(windowLabel(window(), 'de')).toBe('5 Std.')
  })

  it('should derive unknown windows from their length', () => {
    expect(windowLabel(window({ key: 'other', window_minutes: 2_880 }), 'en')).toBe('2 days')
  })
})

describe('relativeAge', () => {
  const now = new Date('2026-12-21T20:04:00.000Z')

  it('should use the given phrase under a minute', () => {
    expect(relativeAge('2026-12-21T20:03:30.000Z', now, 'de-DE', 'gerade eben')).toBe('gerade eben')
  })

  it('should count minutes in German', () => {
    expect(relativeAge('2026-12-21T20:00:00.000Z', now, 'de-DE', 'gerade eben')).toBe('vor 4 Min.')
  })
})
