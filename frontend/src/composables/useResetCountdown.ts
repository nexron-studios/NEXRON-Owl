import { computed, toValue } from 'vue'
import { useNow } from '@vueuse/core'
import { useI18n } from '@/composables/useI18n'
import { countdownParts } from '@/utils/countdown'
import type { MaybeRefOrGetter } from 'vue'

/**
 * Zählt bis zum nächsten Reset eines Limitfensters herunter.
 * `null` und ungültige Zeitstempel sind erwartbare Zustände, weil die
 * Anbieter das Feld nicht garantiert liefern.
 */
export function useResetCountdown(
  resetAt: MaybeRefOrGetter<string | null | undefined>,
) {
  const now = useNow({ interval: 1_000 })
  const { locale, t } = useI18n()

  const target = computed(() => {
    const value = toValue(resetAt)
    if (!value) return undefined
    const date = new Date(value)
    return Number.isNaN(date.getTime()) ? undefined : date
  })

  const remainingMs = computed(() => {
    if (!target.value) return undefined
    return target.value.getTime() - now.value.getTime()
  })

  /** Kompakte Anzeige, z. B. `2:18 Std.` oder `3 T 5 Std.`, Zahl und Einheit getrennt */
  const countdown = computed(() => {
    const difference = remainingMs.value
    if (difference === undefined) return [{ value: '–', unit: '' }]
    if (difference <= 0) return [{ value: t('unit.now'), unit: '' }]
    return countdownParts(difference).map(({ value, unit }) => ({ value, unit: t(`unit.${unit}Short`) }))
  })

  const resetDate = computed(() =>
    target.value
      ? new Intl.DateTimeFormat(locale.value, {
          weekday: 'short',
          hour: '2-digit',
          minute: '2-digit',
        }).format(target.value)
      : undefined,
  )

  const isDue = computed(
    () => remainingMs.value !== undefined && remainingMs.value <= 0,
  )

  return { countdown, resetDate, isDue }
}
