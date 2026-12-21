import { describe, expect, it } from 'vitest'
import { formatCompact, formatDecimal, totalOf } from '../tokens'

describe('totalOf', () => {
  it('should add every token kind including the cache', () => {
    expect(
      totalOf({ input_tokens: 1, output_tokens: 2, cache_write_tokens: 3, cache_read_tokens: 4 }),
    ).toBe(10)
  })
})

describe('formatCompact', () => {
  it('should shorten millions with one decimal in German', () => {
    expect(formatCompact('de', 273_600_000)).toBe('273,6 Mio.')
  })
})

describe('formatDecimal', () => {
  it('should keep one decimal', () => {
    expect(formatDecimal('en', 79.64)).toBe('79.6')
  })
})
