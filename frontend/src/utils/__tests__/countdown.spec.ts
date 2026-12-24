import { describe, expect, it } from 'vitest'
import { countdownParts } from '@/utils/countdown'

const MINUTE = 60_000

describe('countdownParts', () => {
  it('should show days and hours from one day on', () => {
    expect(countdownParts((6 * 1_440 + 23 * 60 + 10) * MINUTE)).toEqual([
      { value: '6', unit: 'day' },
      { value: '23', unit: 'hour' },
    ])
  })

  it('should pad the minutes under a day', () => {
    expect(countdownParts(65 * MINUTE)).toEqual([{ value: '1:05', unit: 'hour' }])
  })

  it('should round a started minute up, so it never reads 0 before the reset', () => {
    expect(countdownParts(1)).toEqual([{ value: '1', unit: 'minute' }])
  })
})
