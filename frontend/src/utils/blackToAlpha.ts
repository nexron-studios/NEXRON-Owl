/**
 * The mascot MP4s sit on black. This turns black into alpha with the curve
 * alpha = 2.2 × (r + g + b) − 0.08, so the dark anti-aliasing seam fades out
 * instead of leaving a black fringe.
 */
const ALPHA_GAIN = 2.2
const ALPHA_OFFSET = 0.08 * 255

/** Works in place on canvas pixels: a copy per video frame would only feed the GC. */
export const blackToAlpha = (pixels: Uint8ClampedArray): void => {
  for (let i = 0; i < pixels.length; i += 4) {
    const brightness = (pixels[i] ?? 0) + (pixels[i + 1] ?? 0) + (pixels[i + 2] ?? 0)
    pixels[i + 3] = ALPHA_GAIN * brightness - ALPHA_OFFSET
  }
}
