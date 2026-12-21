import { computed, ref, shallowRef, watch } from 'vue'
import { createSharedComposable } from '@vueuse/core'
import { api } from '@/api/client'
import { useMedia } from '@/composables/useMedia'
import { ambientFromPixels, type Ambient } from '@/utils/coverAmbient'

/** Enough pixels for two hues, small enough to read back in well under a frame. */
const SAMPLE_SIZE = 32

const sampleAmbient = (image: HTMLImageElement): Ambient | null => {
  const canvas = Object.assign(document.createElement('canvas'), {
    width: SAMPLE_SIZE,
    height: SAMPLE_SIZE,
  })
  const context = canvas.getContext('2d', { willReadFrequently: true })
  if (!context) return null
  context.drawImage(image, 0, 0, SAMPLE_SIZE, SAMPLE_SIZE)
  return ambientFromPixels(context.getImageData(0, 0, SAMPLE_SIZE, SAMPLE_SIZE).data)
}

/**
 * The cover of the playing track and the two glow colours measured from it.
 * Both switch only once the new cover has loaded, so cover, player glow and
 * backdrop change together; a grey or broken cover keeps the previous colours.
 */
export const useCoverAmbient = createSharedComposable(() => {
  const { session } = useMedia()
  const coverVersion = computed(() => session.value?.cover_version)
  const ambient = shallowRef<Ambient | null>(null)
  const coverSrc = ref<string | null>(null)

  watch(
    coverVersion,
    (version, _, onCleanup) => {
      if (!version) {
        coverSrc.value = null
        return
      }
      const src = api.coverUrl(version)
      const image = new Image()
      let isStale = false
      onCleanup(() => {
        isStale = true
      })
      image.onload = () => {
        if (isStale) return
        ambient.value = sampleAmbient(image) ?? ambient.value
        coverSrc.value = src
      }
      image.onerror = (error) => {
        if (!isStale) console.warn('media.cover_failed', { version, error })
      }
      image.src = src
    },
    { immediate: true },
  )

  return { ambient, coverSrc }
})
