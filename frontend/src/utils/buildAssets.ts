/** The hashed bundle files an index.html points to; none under the Vite dev server. */
export const buildAssetsOf = (html: string): string =>
  [...new Set(html.match(/\/assets\/[^"'\s>]+\.(?:js|css)/g) ?? [])].sort().join()
