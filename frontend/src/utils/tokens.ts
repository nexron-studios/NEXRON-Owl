import type { TokenTotals } from '@/api/types'

export const totalOf = (totals: TokenTotals): number =>
  totals.input_tokens + totals.output_tokens + totals.cache_write_tokens + totals.cache_read_tokens
