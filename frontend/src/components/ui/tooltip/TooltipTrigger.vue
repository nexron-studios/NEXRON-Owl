<script setup lang="ts">
import type { TooltipTriggerProps } from "reka-ui"
import { TooltipTrigger } from "reka-ui"
import { inject } from "vue"
import { tooltipTouchKey } from "./touch"

const props = defineProps<TooltipTriggerProps>()

const touch = inject(tooltipTouchKey)
let wasOpenAtPress = false
// WebKit sends click as a plain MouseEvent, so the pointer type is taken from pointerdown.
let isTouchPress = false

// A tap toggles the tooltip of an info trigger. Buttons and links are left
// alone: their tap is their action, and a label popping up on it is noise.
const isTouchOnInfo = (event: PointerEvent) =>
  event.pointerType === "touch" &&
  !(event.currentTarget instanceof Element && event.currentTarget.closest("button, a"))

const handlePointerDown = (event: PointerEvent) => {
  isTouchPress = Boolean(touch) && isTouchOnInfo(event)
  if (!touch || !isTouchPress) return
  wasOpenAtPress = touch.isOpen.value
}

const handleClick = () => {
  if (!touch || !isTouchPress) return
  isTouchPress = false
  // Reka closes the tooltip on click; the toggle has to land after that.
  window.setTimeout(() => {
    touch.isOpenedByTouch.value = !wasOpenAtPress
    touch.isOpen.value = !wasOpenAtPress
  })
}
</script>

<template>
  <TooltipTrigger
    data-slot="tooltip-trigger"
    v-bind="props"
    @pointerdown="handlePointerDown"
    @click="handleClick"
  >
    <slot />
  </TooltipTrigger>
</template>
