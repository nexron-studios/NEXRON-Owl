<script setup lang="ts">
import type { TooltipRootEmits, TooltipRootProps } from "reka-ui"
import { TooltipRoot, useForwardPropsEmits } from "reka-ui"
import { provide, ref, watch } from "vue"
import { tooltipTouchKey } from "./touch"

const props = defineProps<TooltipRootProps>()
const emits = defineEmits<TooltipRootEmits>()

const forwarded = useForwardPropsEmits(props, emits)

// Owned here so a tap on the trigger can open it (see TooltipTrigger).
const isOpen = ref(props.open ?? props.defaultOpen ?? false)
const isOpenedByTouch = ref(false)

// A controlled tooltip still follows its consumer.
watch(
  () => props.open,
  (open) => {
    if (open !== undefined) isOpen.value = open
  },
)

watch(isOpen, (open) => {
  if (!open) isOpenedByTouch.value = false
})

provide(tooltipTouchKey, { isOpen, isOpenedByTouch })
</script>

<template>
  <TooltipRoot
    v-slot="slotProps"
    data-slot="tooltip"
    v-bind="forwarded"
    v-model:open="isOpen"
  >
    <slot v-bind="slotProps" />
  </TooltipRoot>
</template>
