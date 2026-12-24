export type CountdownPart = { value: string; unit: 'day' | 'hour' | 'minute' }

const MS_PER_MINUTE = 60_000
const MINUTES_PER_HOUR = 60
const MINUTES_PER_DAY = 1_440

/** Number and unit apart, so the card can set the number larger: `2:18` h or `3` d `5` h. */
export const countdownParts = (remainingMs: number): CountdownPart[] => {
  const totalMinutes = Math.ceil(remainingMs / MS_PER_MINUTE)
  const days = Math.floor(totalMinutes / MINUTES_PER_DAY)
  const hours = Math.floor((totalMinutes % MINUTES_PER_DAY) / MINUTES_PER_HOUR)
  const minutes = totalMinutes % MINUTES_PER_HOUR

  if (days > 0) {
    return [
      { value: String(days), unit: 'day' },
      { value: String(hours), unit: 'hour' },
    ]
  }
  if (hours > 0) return [{ value: `${hours}:${String(minutes).padStart(2, '0')}`, unit: 'hour' }]
  return [{ value: String(minutes), unit: 'minute' }]
}
