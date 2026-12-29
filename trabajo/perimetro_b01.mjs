import assert from 'node:assert/strict'
import {readFileSync, writeFileSync} from 'node:fs'

const root = new URL('../', import.meta.url)
const read = path => JSON.parse(readFileSync(new URL(path, root), 'utf8').replace(/^\uFEFF/, ''))
const atlas = read('atlas/datos/atlas.json')
const rings = atlas.zones.B01.rings
assert.equal(rings.length, 1, 'El planificador requiere un perímetro simple sin huecos')
const ring = rings[0].map(([x, y]) => [0, 1].map(i =>
  (x - atlas.origin[0]) * atlas.inv[0][i] + (y - atlas.origin[1]) * atlas.inv[1][i]))
assert.deepEqual(ring[0], ring.at(-1))
assert(ring.every(p => p.every(Number.isFinite)))
writeFileSync(new URL('explora/datos/perimetro-b01.json', root), JSON.stringify(ring) + '\n')
