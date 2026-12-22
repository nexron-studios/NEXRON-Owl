<script setup lang="ts">
import { computed } from 'vue'
import { useNow } from '@vueuse/core'
import {
  AudioLines,
  CircleSlash,
  Music,
  Pause,
  Play,
  Repeat,
  Repeat1,
  Shuffle,
  SkipBack,
  SkipForward,
} from '@lucide/vue'
import type { MediaAction, MediaSession } from '@/api/types'
import { useI18n } from '@/composables/useI18n'
import type { MediaState } from '@/composables/useMedia'
import { formatTrackTime, positionAt } from '@/utils/mediaPosition'

const { session, lastSession, state, coverSrc } = defineProps<{
  session: MediaSession | null
  lastSession: MediaSession | null
  state: MediaState
  pendingAction?: MediaAction
  coverSrc: string | null
}>()

const emit = defineEmits<{
  control: [action: MediaAction]
}>()

const { t } = useI18n()
const now = useNow({ interval: 1_000 })

const isSpotify = computed(() => session?.app_name === 'Spotify')
/** Shuffle and repeat light up in the app's own colour, like in Spotify. */
const activeClass = computed(() =>
  isSpotify.value ? 'aria-pressed:text-spotify' : 'aria-pressed:text-ice',
)

const progress = computed(() => {
  if (!session) return null
  const position = positionAt(session, now.value.getTime())
  const duration = session.duration_seconds
  if (position === null || !duration) return null
  return {
    ratio: Math.min(1, position / duration),
    elapsed: formatTrackTime(position),
    remaining: formatTrackTime(duration - position),
  }
})

const empty = computed(() => {
  if (state === 'unavailable') {
    return {
      icon: CircleSlash,
      source: t('player.region'),
      title: t('player.unavailableTitle'),
      text: t('player.unavailableHint'),
    }
  }
  return {
    icon: Music,
    source: lastSession?.app_name ?? t('player.region'),
    title: t('player.idleTitle'),
    text: lastSession
      ? t('player.idleLast', { title: lastSession.title, artist: lastSession.artist })
      : t('player.idleHint'),
  }
})
</script>

<template>
  <section
    :aria-label="t('player.region')"
    :aria-busy="state === 'loading'"
    class="glass relative h-full min-h-0 overflow-hidden"
  >
    <div
      aria-hidden="true"
      class="pointer-events-none absolute inset-0 -z-10"
      style="background: radial-gradient(120% 90% at 10% 0%, color-mix(in srgb, var(--ambient-1) 38%, transparent), transparent 62%)"
    />

    <div v-if="state === 'loading'" class="grid h-full grid-rows-[auto_auto_1fr] gap-3 px-5 py-[18px]">
      <div class="flex items-center gap-4">
        <div class="skeleton size-[104px] flex-none rounded-[14px]" />
        <div class="grid flex-1 gap-2.5">
          <div class="skeleton h-3 w-16" />
          <div class="skeleton h-6 w-3/4" />
          <div class="skeleton h-3.5 w-1/2" />
        </div>
      </div>
      <div class="grid gap-1.5">
        <div class="skeleton h-[5px]" />
        <div class="flex justify-between">
          <div class="skeleton h-3 w-8" />
          <div class="skeleton h-3 w-8" />
        </div>
      </div>
      <div class="flex items-center justify-center gap-6 *:skeleton *:rounded-full">
        <div class="size-11" />
        <div class="size-12" />
        <div class="size-[60px]" />
        <div class="size-12" />
        <div class="size-11" />
      </div>
    </div>

    <div
      v-else-if="state === 'active' && session"
      class="grid h-full animate-in grid-rows-[auto_auto_1fr] gap-3 px-5 py-[18px] fade-in ease-out"
    >
      <div class="flex min-w-0 items-center gap-4">
        <div
          class="relative size-[104px] flex-none overflow-hidden rounded-[14px] bg-glass-strong shadow-[0_10px_24px_rgb(0_0_0/0.4)] after:absolute after:inset-0 after:rounded-[inherit] after:shadow-[inset_0_1px_0_rgb(255_255_255/0.3)]"
        >
          <img
            v-if="coverSrc"
            :key="coverSrc"
            :src="coverSrc"
            alt=""
            width="104"
            height="104"
            class="size-full animate-[cover-swap_220ms_var(--ease-out-quart)] object-cover"
          />
        </div>
        <div class="min-w-0">
          <p
            class="flex items-center gap-1.5 text-[0.6875rem] font-[600] tracking-[0.08em] uppercase"
            :class="isSpotify ? 'text-spotify' : 'text-ink-muted'"
          >
            <!-- Spotify's own glyph (via Simple Icons, CC0): Lucide has no brand marks. -->
            <svg
              v-if="isSpotify"
              viewBox="0 0 24 24"
              class="size-4 fill-current"
              aria-hidden="true"
            >
              <path
                d="M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z"
              />
            </svg>
            <AudioLines v-else class="size-3.5" aria-hidden="true" />
            {{ session.app_name }}
          </p>
          <p class="mt-1.5 truncate text-[1.4375rem] font-[600] tracking-[-0.02em]">
            {{ session.title }}
          </p>
          <p class="mt-[3px] truncate text-sm font-[500] text-ink-muted">{{ session.artist }}</p>
        </div>
      </div>

      <div v-if="progress" class="grid gap-1.5">
        <div aria-hidden="true" class="relative h-[5px] overflow-hidden rounded-full bg-white/16">
          <!-- Linear over the full 1 s tick: the fill stands for elapsed time, the one
               place motion.md allows linear. Keyed by track so a new song starts
               from zero instead of sliding back. -->
          <div
            :key="`${session.title}-${session.artist}`"
            class="absolute inset-0 origin-left rounded-[inherit] bg-ink transition-transform duration-1000 ease-linear"
            :style="{ transform: `scaleX(${progress.ratio})` }"
          />
        </div>
        <div class="flex justify-between text-[0.6875rem] font-[500] text-ink-muted tabular-nums">
          <span>{{ progress.elapsed }}</span>
          <span>−{{ progress.remaining }}</span>
        </div>
      </div>

      <div
        class="flex items-center justify-center gap-6 *:grid *:touch-manipulation *:place-items-center *:rounded-full"
      >
        <button
          type="button"
          class="motion-press relative size-11 text-ink-muted after:absolute after:bottom-1 after:size-1 after:rounded-full after:bg-current after:opacity-0 disabled:opacity-40 aria-pressed:after:opacity-100"
          :class="activeClass"
          :aria-label="t('player.shuffle')"
          :aria-pressed="session.shuffle ?? false"
          :aria-busy="pendingAction === 'toggle_shuffle'"
          :disabled="session.shuffle === null"
          @click="emit('control', 'toggle_shuffle')"
        >
          <Shuffle class="size-5" aria-hidden="true" />
        </button>
        <button
          type="button"
          class="motion-press size-12 text-ink"
          :aria-label="t('player.previous')"
          :aria-busy="pendingAction === 'previous'"
          @click="emit('control', 'previous')"
        >
          <SkipBack class="size-[26px] fill-current" aria-hidden="true" />
        </button>
        <button
          type="button"
          class="motion-press size-[60px] bg-ink text-shell-950 shadow-[0_6px_20px_rgb(0_0_0/0.35)]"
          :aria-label="session.status === 'playing' ? t('player.pause') : t('player.play')"
          :aria-busy="pendingAction === 'play_pause'"
          @click="emit('control', 'play_pause')"
        >
          <Pause v-if="session.status === 'playing'" class="size-[26px] fill-current" aria-hidden="true" />
          <Play v-else class="size-[26px] translate-x-px fill-current" aria-hidden="true" />
        </button>
        <button
          type="button"
          class="motion-press size-12 text-ink"
          :aria-label="t('player.next')"
          :aria-busy="pendingAction === 'next'"
          @click="emit('control', 'next')"
        >
          <SkipForward class="size-[26px] fill-current" aria-hidden="true" />
        </button>
        <button
          type="button"
          class="motion-press relative size-11 text-ink-muted after:absolute after:bottom-1 after:size-1 after:rounded-full after:bg-current after:opacity-0 disabled:opacity-40 aria-pressed:after:opacity-100"
          :class="activeClass"
          :aria-label="t(`player.repeat.${session.repeat ?? 'off'}`)"
          :aria-pressed="(session.repeat ?? 'off') !== 'off'"
          :aria-busy="pendingAction === 'cycle_repeat'"
          :disabled="session.repeat === null"
          @click="emit('control', 'cycle_repeat')"
        >
          <Repeat1 v-if="session.repeat === 'one'" class="size-5" aria-hidden="true" />
          <Repeat v-else class="size-5" aria-hidden="true" />
        </button>
      </div>
    </div>

    <div v-else class="flex h-full animate-in items-center gap-[18px] px-5 py-[18px] fade-in ease-out">
      <div
        class="grid size-[104px] flex-none place-items-center rounded-[14px] bg-white/6 shadow-[inset_0_1px_0_rgb(255_255_255/0.12)]"
      >
        <component :is="empty.icon" class="size-[38px] text-ink-subtle" aria-hidden="true" />
      </div>
      <div class="min-w-0">
        <p class="text-[0.6875rem] font-[600] tracking-[0.08em] text-ink-subtle uppercase">
          {{ empty.source }}
        </p>
        <p class="mt-1.5 text-xl font-[600] tracking-[-0.02em]">{{ empty.title }}</p>
        <p class="mt-[3px] text-sm leading-[1.45] font-[500] text-ink-muted">{{ empty.text }}</p>
      </div>
    </div>
  </section>
</template>
