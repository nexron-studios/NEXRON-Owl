<script setup lang="ts">
import type { TooltipProviderProps } from "reka-ui"
import { TooltipProvider } from "reka-ui"

// Reka's default delay: a pointer passing over does not flash a label, and only
// the first tooltip waits. On the touch panel a tap opens at once (TooltipTrigger).
const props = defineProps<TooltipProviderProps>()
</script>

<template>
  <TooltipProvider v-bind="props">
    <slot />
  </TooltipProvider>
</template>
