/**
 * The two background colours for the ambient glow, measured from an album
 * cover. Pixels are binned by hue and weighted by saturation squared, so a
 * vivid accent wins over a large muted area.
 */

const HUE_BUCKETS = 12
const MIN_SATURATION = 0.18
const MIN_BRIGHTNESS = 40
/** Dark covers would give a muddy glow, so colours are lifted to this peak. */
const VISIBLE_PEAK = 170
/** A second hue must carry this share of the first to count as its own colour. */
const SECOND_HUE_SHARE = 0.08
const SECOND_DIM = 0.8
const ONE_HUE_DIM = 0.6

interface Bucket {
  weight: number
  r: number
  g: number
  b: number
  index: number
}

export type Ambient = readonly [primary: string, secondary: string]

const toHex = (rgb: readonly number[]): string =>
  `#${rgb.map((v) => Math.round(v).toString(16).padStart(2, '0')).join('')}`

const lift = (rgb: readonly number[]): number[] => {
  const peak = Math.max(...rgb, 1)
  const factor = peak < VISIBLE_PEAK ? VISIBLE_PEAK / peak : 1
  return rgb.map((v) => Math.min(255, v * factor))
}

const hueBucket = (r: number, g: number, b: number, max: number, min: number): number => {
  const delta = max - min || 1
  const hue =
    max === r ? ((g - b) / delta + 6) % 6 : max === g ? (b - r) / delta + 2 : (r - g) / delta + 4
  return Math.floor((hue / 6) * HUE_BUCKETS) % HUE_BUCKETS
}

const hueDistance = (a: number, b: number): number =>
  Math.min(Math.abs(a - b), HUE_BUCKETS - Math.abs(a - b))

const average = (bucket: Bucket): number[] => [
  bucket.r / bucket.weight,
  bucket.g / bucket.weight,
  bucket.b / bucket.weight,
]

/** `pixels` is RGBA, as `ImageData.data` delivers it. `null` for a grey cover. */
export const ambientFromPixels = (pixels: ArrayLike<number>): Ambient | null => {
  const buckets: Bucket[] = Array.from({ length: HUE_BUCKETS }, (_, index) => ({
    weight: 0,
    r: 0,
    g: 0,
    b: 0,
    index,
  }))

  for (let i = 0; i < pixels.length; i += 4) {
    const r = pixels[i] ?? 0
    const g = pixels[i + 1] ?? 0
    const b = pixels[i + 2] ?? 0
    const max = Math.max(r, g, b)
    const min = Math.min(r, g, b)
    const saturation = max ? (max - min) / max : 0
    if (saturation < MIN_SATURATION || max < MIN_BRIGHTNESS) continue
    const bucket = buckets[hueBucket(r, g, b, max, min)]
    if (!bucket) continue
    const weight = saturation * saturation * (max / 255)
    bucket.weight += weight
    bucket.r += r * weight
    bucket.g += g * weight
    bucket.b += b * weight
  }

  const ranked = buckets.filter((bucket) => bucket.weight > 0).sort((a, b) => b.weight - a.weight)
  const first = ranked[0]
  if (!first) return null

  const far = ranked.find((bucket) => hueDistance(bucket.index, first.index) >= 2)
  const second = far && far.weight > first.weight * SECOND_HUE_SHARE ? far : ranked[1]
  // One-hue covers: a darker shade of the same colour keeps the two glows apart.
  const secondRgb = second ? average(second) : average(first).map((v) => v * ONE_HUE_DIM)

  return [toHex(lift(average(first))), toHex(lift(secondRgb).map((v) => v * SECOND_DIM))]
}
