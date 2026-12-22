import { describe, expect, it } from 'vitest'
import { blackToAlpha } from '../blackToAlpha'

describe('blackToAlpha', () => {
  it('should make black transparent, keep bright pixels opaque and fade the seam', () => {
    const pixels = new Uint8ClampedArray([0, 0, 0, 255, 217, 119, 87, 255, 20, 10, 10, 255])

    blackToAlpha(pixels)

    expect(Array.from(pixels)).toEqual([0, 0, 0, 0, 217, 119, 87, 255, 20, 10, 10, 68])
  })
})
