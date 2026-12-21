import { describe, expect, it } from 'vitest'
import type { SystemStats } from '@/api/types'
import { gaugesOf } from '../systemGauges'

const GB = 1024 ** 3

const stats = (overrides: Partial<SystemStats> = {}): SystemStats => ({
  cpu: { load_percent: 28.8, temperature_c: null, power_w: null },
  gpu: { name: 'RTX', load_percent: 18, temperature_c: 46, power_w: 50.12 },
  memory: { used_bytes: 28 * GB, total_bytes: 64 * GB },
  captured_at: '2026-12-21T22:17:11Z',
  ...overrides,
})

describe('gaugesOf', () => {
  it('should format the three rows for the German locale', () => {
    const [cpu, gpu, ram] = gaugesOf(stats(), 'de-DE')
    expect(cpu).toMatchObject({ value: '29', details: [], isHot: false })
    expect(gpu).toMatchObject({ value: '18', details: ['46 °C', '50 W'], fill: 0.18 })
    expect(ram).toMatchObject({ value: '28,0', unit: 'GB', details: ['64 GB'], fill: 0.4375 })
  })

  it('should mark a GPU at 85 °C as running hot', () => {
    const gpu = gaugesOf(stats({ gpu: { name: 'RTX', load_percent: 40, temperature_c: 85, power_w: null } }), 'de-DE')[1]
    expect(gpu?.isHot).toBe(true)
  })

  it('should keep the GPU row with an unknown value when there is no GPU', () => {
    expect(gaugesOf(stats({ gpu: null }), 'de-DE')[1]).toMatchObject({ value: null, fill: 0, details: [] })
  })
})
