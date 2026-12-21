// Regenerates the Tauri bundle icons from docs/brand/glyph.svg, the one source of the owl.
// Like NEXRON-Bull and NEXRON-Manta, the icon puts the mark on a dark rounded tile, edge to
// edge, so the three sit alike in the taskbar. Run from desktop/: `npm run icons`.
import { execFileSync } from 'node:child_process'
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { basename, join } from 'node:path'

const SOURCE = '../docs/brand/glyph.svg'
const TAURI_ICONS = 'src-tauri/icons'
const CANVAS = 1024
// The kiosk background (body in frontend/src/assets/main.css).
const TILE_FILL = '#07090d'
const TILE_RADIUS = 200
// The owl is wide and flat; 0.78 of the canvas keeps eyes and beak apart at 16 to 32 px.
const OWL_SCALE = 0.78

/** The owl's viewBox and inner markup; fails loudly instead of producing a broken icon. */
const readOwl = (source) => {
  const root = source.match(/<svg\b[^>]*>/)
  const viewBox = root?.[0].match(/viewBox=["']([^"']+)["']/)?.[1]
  const fill = root?.[0].match(/fill=["']([^"']+)["']/)?.[1]
  if (!root || !viewBox || !fill) throw new Error(`${SOURCE}: no <svg> root with viewBox and fill`)
  const inner = source.slice(source.indexOf(root[0]) + root[0].length, source.lastIndexOf('</svg>'))
  return { viewBox, fill, inner }
}

const tileSvg = ({ viewBox, fill, inner }) => {
  const size = CANVAS * OWL_SCALE
  const offset = (CANVAS - size) / 2
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${CANVAS} ${CANVAS}"><rect width="${CANVAS}" height="${CANVAS}" rx="${TILE_RADIUS}" fill="${TILE_FILL}"/><svg x="${offset}" y="${offset}" width="${size}" height="${size}" viewBox="${viewBox}" fill="${fill}">${inner}</svg></svg>`
}

const work = mkdtempSync(join(tmpdir(), 'owl-icons-'))
try {
  const tile = join(work, 'tile.svg')
  writeFileSync(tile, tileSvg(readOwl(readFileSync(SOURCE, 'utf8'))))
  execFileSync('npx', ['tauri', 'icon', tile, '-o', join(work, 'out')], { stdio: 'ignore', shell: true })
  cpSync(join(work, 'out'), TAURI_ICONS, {
    recursive: true,
    filter: (path) => !['android', 'ios'].includes(basename(path))
  })
} finally {
  rmSync(work, { recursive: true, force: true })
}
console.log('icons written to', TAURI_ICONS)
