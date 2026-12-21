import { describe, expect, it } from 'vitest'
import { isLow, phoneOf } from '../batteries'

describe('isLow', () => {
  it('should treat 20 percent as low and 21 as fine', () => {
    expect([isLow(20), isLow(21)]).toEqual([true, false])
  })
})

describe('phoneOf', () => {
  it('should prefer the iPhone over other devices', () => {
    const devices = [
      { name: 'Pixel Buds', percent: 40 },
      { name: 'Jonas iPhone', percent: 87 },
    ]

    expect(phoneOf(devices)).toEqual({ percent: 87, label: undefined })
  })

  it('should show another device under its own name', () => {
    expect(phoneOf([{ name: 'MX Master 3', percent: 40 }])).toEqual({
      percent: 40,
      label: 'MX Master 3',
    })
  })
})
