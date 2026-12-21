import type { TokenTotals } from '@/api/types'

export const totalOf = (totals: TokenTotals): number =>
  totals.input_tokens + totals.output_tokens + totals.cache_write_tokens + totals.cache_read_tokens

export const formatCompact = (locale: string, value: number): string =>
  new Intl.NumberFormat(locale, { notation: 'compact', maximumFractionDigits: 1 }).format(value)

export const formatDecimal = (locale: string, value: number): string =>
  new Intl.NumberFormat(locale, { maximumFractionDigits: 1 }).format(value)
