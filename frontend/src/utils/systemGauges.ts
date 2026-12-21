import type { SystemStats } from '@/api/types'

/** From here a load or a temperature counts as "running hot" and turns the ring amber. */
const HOT_LOAD_PERCENT = 90
const HOT_TEMPERATURE_C = 85
const BYTES_PER_GB = 1024 ** 3

export const gaugeKindList = ['cpu', 'gpu', 'ram'] as const
export type GaugeKind = (typeof gaugeKindList)[number]

export interface Gauge {
  kind: GaugeKind
  /** 0..1, how far the ring is drawn. */
  fill: number
  /** The big number, already formatted; `null` when the value is unknown. */
  value: string | null
  unit: string
  /** Temperature and power, or the RAM total. Empty when nothing is known. */
  details: string[]
  isHot: boolean
}

const clampFill = (percent: number): number => Math.min(1, Math.max(0, percent / 100))

const formatNumber = (locale: string, value: number, digits = 0): string =>
  new Intl.NumberFormat(locale, { maximumFractionDigits: digits, minimumFractionDigits: digits }).format(value)

const sensorDetails = (
  locale: string,
  temperature: number | null,
  power: number | null,
): string[] => [
  ...(temperature === null ? [] : [`${formatNumber(locale, temperature)} °C`]),
  ...(power === null ? [] : [`${formatNumber(locale, power)} W`]),
]

/** The three rows of the PC panel; a missing GPU keeps its row with an unknown value. */
export const gaugesOf = (stats: SystemStats, locale: string): Gauge[] => {
  const { cpu, gpu, memory } = stats
  const usedGb = memory.used_bytes / BYTES_PER_GB
  const totalGb = memory.total_bytes / BYTES_PER_GB
  return [
    {
      kind: 'cpu',
      fill: clampFill(cpu.load_percent),
      value: formatNumber(locale, cpu.load_percent),
      unit: '%',
      details: sensorDetails(locale, cpu.temperature_c, cpu.power_w),
      isHot:
        cpu.load_percent >= HOT_LOAD_PERCENT || (cpu.temperature_c ?? 0) >= HOT_TEMPERATURE_C,
    },
    {
      kind: 'gpu',
      fill: gpu ? clampFill(gpu.load_percent) : 0,
      value: gpu ? formatNumber(locale, gpu.load_percent) : null,
      unit: '%',
      details: gpu ? sensorDetails(locale, gpu.temperature_c, gpu.power_w) : [],
      isHot: gpu
        ? gpu.load_percent >= HOT_LOAD_PERCENT || (gpu.temperature_c ?? 0) >= HOT_TEMPERATURE_C
        : false,
    },
    {
      kind: 'ram',
      fill: totalGb ? usedGb / totalGb : 0,
      value: formatNumber(locale, usedGb, 1),
      unit: 'GB',
      details: [formatNumber(locale, Math.round(totalGb)) + ' GB'],
      isHot: totalGb > 0 && usedGb / totalGb >= HOT_LOAD_PERCENT / 100,
    },
  ]
}
