<!-- Same boxes as ProviderCard, so nothing moves when the values land. -->
<template>
  <article
    class="glass flex h-full min-h-0 min-w-0 flex-col overflow-hidden px-[18px] pt-4 pb-3.5"
    aria-hidden="true"
  >
    <header class="flex items-center gap-2.5">
      <span class="skeleton size-[30px] shrink-0 rounded-[9px]" />
      <span class="grid flex-1 gap-1.5">
        <span class="skeleton h-3.5 w-28" />
        <span class="skeleton h-3 w-20" />
      </span>
      <span class="skeleton h-6 w-16 shrink-0 rounded-full" />
    </header>

    <div class="mt-4 grid min-h-0 flex-1 grid-cols-[1fr_auto] gap-1.5">
      <div class="flex min-w-0 flex-col justify-between gap-2.5">
        <span class="skeleton h-9 w-[88px]" />
        <div class="grid gap-[9px]">
          <span v-for="index in 2" :key="index" class="grid gap-[5px]">
            <span class="skeleton h-5 w-32" />
            <span class="skeleton h-2 rounded-full" />
          </span>
        </div>
      </div>
      <span class="skeleton -mt-2.5 -mr-2.5 -mb-2 size-[104px] self-end rounded-inner" />
    </div>

    <footer class="mt-3 flex justify-between">
      <span class="skeleton h-2.5 w-[70px]" />
    </footer>
  </article>
</template>
