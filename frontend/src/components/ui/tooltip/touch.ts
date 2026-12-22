import type { InjectionKey, Ref } from 'vue'

/** Lets a trigger open its tooltip by tap: touch has no hover to do it. */
export interface TooltipTouchContext {
  isOpen: Ref<boolean>
  /** True while the tooltip was opened by a tap, so the content still animates in. */
  isOpenedByTouch: Ref<boolean>
}

export const tooltipTouchKey: InjectionKey<TooltipTouchContext> = Symbol('tooltipTouch')
