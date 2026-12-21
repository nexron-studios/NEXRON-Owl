import { severityOf } from '@/theme/brands'
import type { Severity } from '@/theme/brands'
import type { Language } from '@/composables/useI18n'
import type { PlanTier, ProviderStatus, ProviderUsage, UsageWindow } from '@/api/types'

export const quotaBadgeList = ['signedOut', 'critical', 'stale', 'live'] as const
export type QuotaBadge = (typeof quotaBadgeList)[number]

const TIER_LABEL: Record<PlanTier, string> = { pro: 'Pro', max5: 'Max 5×', max20: 'Max 20×' }

const AUTH_STATUSES: ReadonlySet<ProviderStatus> = new Set(['auth_missing', 'auth_expired', 'unauthorized'])

/** Fill colour of a meter and of the big number, per severity. */
export const SEVERITY_COLOR: Record<Severity, string> = {
  ok: 'var(--tone)',
  warning: 'var(--color-warn)',
  critical: 'var(--color-crit)',
}

const KNOWN_WINDOWS: Record<Language, Record<string, string>> = {
  de: {
    five_hour: '5 Std.',
    seven_day: '7 Tage',
    seven_day_opus: '7 Tage · Opus',
    seven_day_oauth_apps: '7 Tage · Apps',
    monthly: '30 Tage',
  },
  en: {
    five_hour: '5 hours',
    seven_day: '7 days',
    seven_day_opus: '7 days · Opus',
    seven_day_oauth_apps: '7 days · Apps',
    monthly: '30 days',
  },
}

const MINUTES_PER_HOUR = 60
const MINUTES_PER_DAY = 1_440

export const isAuthStatus = (status: ProviderStatus | null): boolean =>
  status !== null && AUTH_STATUSES.has(status)

/** The shortest window matters day to day, so the backend marks it primary. */
export const primaryWindow = (provider: ProviderUsage): UsageWindow | undefined =>
  provider.windows.find((window) => window.primary) ?? provider.windows[0]

/** Primary window first, the rest in backend order. */
export const orderedWindows = (provider: ProviderUsage): UsageWindow[] => {
  const primary = primaryWindow(provider)
  if (!primary) return []
  return [primary, ...provider.windows.filter((window) => window !== primary)]
}

export const clampPercent = (value: number): number => Math.min(100, Math.max(0, value))

/** The whole percent every figure, bar, badge and mascot judges by, so they never disagree. */
export const roundedPercent = (value: number): number => Math.round(clampPercent(value))

export const tierLabel = (provider: ProviderUsage): string | null =>
  provider.tier ? TIER_LABEL[provider.tier] : provider.plan

/** One badge per card, the most urgent wins. */
export const quotaBadge = (provider: ProviderUsage, backendDown: boolean): QuotaBadge | undefined => {
  if (isAuthStatus(provider.status) || isAuthStatus(provider.warning_status)) return 'signedOut'
  const primary = primaryWindow(provider)
  if (primary && severityOf(roundedPercent(primary.remaining_percent)) === 'critical') return 'critical'
  if (provider.stale || backendDown) return 'stale'
  if (provider.status === 'ok' && primary) return 'live'
  return undefined
}

export const windowLabel = (window: UsageWindow, language: Language): string => {
  const known = KNOWN_WINDOWS[language][window.key]
  if (known !== undefined) return known

  const minutes = window.window_minutes
  if (!minutes) return window.label
  const isGerman = language === 'de'
  if (minutes % MINUTES_PER_DAY === 0) {
    const days = minutes / MINUTES_PER_DAY
    if (isGerman) return `${days} ${days === 1 ? 'Tag' : 'Tage'}`
    return `${days} ${days === 1 ? 'day' : 'days'}`
  }
  if (minutes % MINUTES_PER_HOUR === 0) {
    const hours = minutes / MINUTES_PER_HOUR
    if (isGerman) return `${hours} Std.`
    return `${hours} ${hours === 1 ? 'hour' : 'hours'}`
  }
  return isGerman ? `${minutes} Min.` : `${minutes} minutes`
}

/** "vor 4 Min.", "vor 2 Std.", "vor 3 Tagen"; under a minute the caller's `justNow`. */
export const relativeAge = (fetchedAt: string, now: Date, locale: string, justNow: string): string => {
  const ageMinutes = Math.max(0, (now.getTime() - new Date(fetchedAt).getTime()) / 60_000)
  const formatter = new Intl.RelativeTimeFormat(locale, { numeric: 'auto', style: 'short' })

  if (ageMinutes < 1) return justNow
  if (ageMinutes < MINUTES_PER_HOUR) return formatter.format(-Math.round(ageMinutes), 'minute')
  if (ageMinutes < MINUTES_PER_DAY) return formatter.format(-Math.round(ageMinutes / MINUTES_PER_HOUR), 'hour')
  return formatter.format(-Math.round(ageMinutes / MINUTES_PER_DAY), 'day')
}
