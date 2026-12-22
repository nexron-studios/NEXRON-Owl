import { describe, expect, it } from 'vitest'
import { buildAssetsOf } from '../buildAssets'

const page = (js: string, css: string) =>
  `<link rel="icon" href="/favicon.svg"><script type="module" crossorigin src="/assets/${js}"></script>` +
  `<link rel="stylesheet" crossorigin href="/assets/${css}">`

describe('buildAssetsOf', () => {
  it('should list the hashed script and stylesheet', () => {
    expect(buildAssetsOf(page('index-A1.js', 'index-B1.css'))).toBe(
      '/assets/index-A1.js,/assets/index-B1.css',
    )
  })

  it('should be empty for a page without a build', () => {
    expect(buildAssetsOf('<script type="module" src="/src/main.ts"></script>')).toBe('')
  })
})
