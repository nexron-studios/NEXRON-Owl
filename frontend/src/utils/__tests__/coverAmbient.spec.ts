import { describe, expect, it } from 'vitest'
import { ambientFromPixels } from '../coverAmbient'

const fill = (...colors: Array<[number, number, number, number]>): number[] =>
  colors.flatMap(([r, g, b, count]) => Array.from({ length: count }, () => [r, g, b, 255]).flat())

describe('ambientFromPixels', () => {
  it('should return null for a cover without colour', () => {
    expect(ambientFromPixels(fill([128, 128, 128, 50], [10, 10, 10, 50]))).toBeNull()
  })

  it('should pick the vivid hue over a larger muted area', () => {
    const [primary] = ambientFromPixels(fill([170, 150, 130, 80], [0, 0, 255, 20]))!
    expect(primary).toBe('#0000ff')
  })

  it('should use a second, distinct hue for the secondary colour', () => {
    expect(ambientFromPixels(fill([0, 0, 255, 60], [255, 0, 0, 40]))).toEqual(['#0000ff', '#cc0000'])
  })

  it('should lift a dark single-hue cover and darken its secondary', () => {
    expect(ambientFromPixels(fill([0, 0, 85, 10]))).toEqual(['#0000aa', '#000088'])
  })
})
