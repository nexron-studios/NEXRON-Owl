import { inject, type InjectionKey, type Ref } from 'vue'

/** Lets a trigger open its tooltip by tap: touch has no hover to do it. */
export interface TooltipTouchContext {
  isOpen: Ref<boolean>
  /** True while the tooltip was opened by a tap, so the content still animates in. */
  isOpenedByTouch: Ref<boolean>
}

export const tooltipTouchKey: InjectionKey<TooltipTouchContext> = Symbol('tooltipTouch')

/** Trigger and content always sit inside our Tooltip, which provides the context. */
export const injectTooltipTouch = (): TooltipTouchContext => {
  const context = inject(tooltipTouchKey)
  if (!context) throw new Error('Tooltip parts must be placed inside <Tooltip>')
  return context
}
