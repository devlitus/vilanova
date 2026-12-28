// Diagnóstico de dos barreras puntuales y un enlace de lote en Explora.
import assert from 'node:assert/strict'
import {readFileSync, writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {walk} from '../app/proyecto/src/ciudad.js'
import {Streets} from '../explora/src/rutas.js'

const root = new URL('../', import.meta.url)
const path = (name, extension) => new URL(`explora/pruebas/${name}-b01.${extension}`, root)
const read = url => readFileSync(url, 'utf8').replace(/^\uFEFF/, '')
const json = name => JSON.parse(read(path(name, 'json')))
function rows(name) {
  const [header, ...lines] = read(path(name, 'csv')).trimEnd().split(/\r?\n/)
  const keys = header.split(';')
  return lines.map(line => {
    const values = line.split(';')
    assert.equal(values.length, keys.length)
    return Object.fromEntries(keys.map((key, index) => [key, values[index]]))
  })
}

let streets
let baseGrid
globalThis.window = {pack(id, meta, packed) {
  assert.equal(id, 'base')
  const binary = gunzipSync(Buffer.from(packed, 'base64'))
  let offset = binary.byteOffset
  const files = meta.map(([, length]) => {
    const start = offset
    offset += (length + 3) & ~3
    return binary.buffer.slice(start, start + length)
  })
  baseGrid = new Uint8Array(files[0].slice(0))
  streets = new Streets(files)
}}
await import('../explora/datos/negocios.js')
await import('../explora/datos/base.js')

const axes = new Map(json('tramos').map(axis => [axis.id, axis]))
const nodes = new Map(rows('nodos').map(row => [row.ID, row]))
const barriers = rows('rodeos-bolardos')
const osm = read(new URL('app/proyecto/geodatos/centro.osm', root))
const ways = new Map(JSON.parse(read(new URL('global/fuentes/ejes.json', root)))
  .elements.filter(element => element.type === 'way').map(way => [way.id, way.tags]))
const atlas = JSON.parse(read(new URL('atlas/datos/atlas.json', root)))
const [ring] = atlas.zones.B01.rings.map(ring => ring.map(([x, y]) =>
  [0, 1].map(i => (x - atlas.origin[0]) * atlas.inv[0][i] + (y - atlas.origin[1]) * atlas.inv[1][i])))
const inB01 = ([x, y]) => ring.reduce((inside, [u, v], i) => {
  const [s, t] = ring[(i + 1) % ring.length]
  return (v > y) !== (t > y) && x < u + (s - u) * (y - v) / (t - v) ? !inside : inside
}, false)
const at = (point, vector, metres) => point.map((value, i) => value + vector[i] * metres)
const difference = (a, b) => a.map((value, i) => value - b[i])
const unit = vector => vector.map(value => value / Math.hypot(...vector))
const distance = (a, b) => Math.hypot(...difference(a, b))
const same = (a, b) => distance(a, b) < 1e-8
const cell = ([x, y]) => (1000 + Math.round(y * 4)) * 3601 + 2400 + Math.round(x * 4)
const pavement = point => streets.pav[cell(point)]
const usable = point => inB01(point) && streets.free(...point) && Boolean(pavement(point))
const nodeXY = id => [+nodes.get(id).X, +nodes.get(id).Y]
const sideNames = ['izquierda', 'derecha']
const station = 2
const searchLimit = 12
const stepLimit = .05
const minimumOffset = .75

function orient(axis, start, end) {
  const xy = same(axis.xy[0], start) ? axis.xy : axis.xy.toReversed()
  assert(same(xy[0], start) && same(xy.at(-1), end), axis.id)
  return xy
}

// Los centros de celda son múltiplos de 0,25 m. Modificar el desplazamiento
// solo cuando se cruza un borde permite localizar el cambio de clase exacto.
function lateralLimit(origin, vector, accepts) {
  if (!accepts(origin)) return 0
  const crossings = [0, searchLimit]
  for (let dim = 0; dim < 2; dim++) {
    if (Math.abs(vector[dim]) < 1e-12) continue
    const end = origin[dim] + vector[dim] * searchLimit
    const first = Math.ceil(4 * Math.min(origin[dim], end) - .5)
    const last = Math.floor(4 * Math.max(origin[dim], end) - .5)
    for (let i = first; i <= last; i++) {
      const metres = ((i + .5) / 4 - origin[dim]) / vector[dim]
      if (metres > 0 && metres < searchLimit) crossings.push(metres)
    }
  }
  crossings.sort((a, b) => a - b)
  for (let i = 1; i < crossings.length; i++) {
    if (!accepts(at(origin, vector, (crossings[i - 1] + crossings[i]) / 2))) return crossings[i - 1]
  }
  return null
}

function simulate(line) {
  const player = {x: line[0][0], y: line[0][1]}
  if (!usable(line[0])) return null
  let z = streets.height(player.x, player.y)
  assert(Number.isFinite(z))
  let steps = 0
  let metres = 0
  let jump = 0
  for (const [x, y] of line.slice(1)) {
    while (Math.hypot(x - player.x, y - player.y) > 1e-8) {
      const step = Math.min(stepLimit, Math.hypot(x - player.x, y - player.y))
      const moved = walk(streets, player, Math.atan2(x - player.x, player.y - y), 1, 0, step)
      if (moved < step - 1e-10 || !usable([player.x, player.y])) return null
      steps++
      metres += moved
      const next = streets.height(player.x, player.y)
      assert(Number.isFinite(next))
      jump = Math.max(jump, Math.abs(next - z))
      z = next
    }
  }
  return {steps, metres, jump, hits: 0, error: distance([player.x, player.y], line.at(-1))}
}

function assay(id, xy, acceso, reproducirChrome) {
  const a = simulate(xy)
  const b = simulate(xy.toReversed())
  if (!a || !b) return null
  assert(Math.abs(a.metres - b.metres) < 1e-6)
  return {id, xy, a, b, acceso, reproducirChrome}
}

function toSegment(point, a, b) {
  const u = difference(point, a)
  const v = difference(b, a)
  const t = Math.max(0, Math.min(1, (u[0] * v[0] + u[1] * v[1]) / (v[0] ** 2 + v[1] ** 2)))
  return distance(point, at(a, v, t))
}

const ensayos = []
const bolardos = barriers.map(row => {
  const {Nodo: id, Origen: from, Destino: to} = row
  const origin = nodeXY(id)
  const [a, b] = row.Tramos.split(',').map(key => axes.get(key))
  assert.equal(a.osm, b.osm)
  assert.equal(a.acceso, b.acceso)
  assert.equal(nodes.get(id).Barrera, 'bollard')
  const node = osm.match(new RegExp(`<node id="${id.slice(1)}"[^>]*>[\\s\\S]*?</node>`))?.[0]
  assert(node, id)
  const tags = Object.fromEntries(Array.from(node.matchAll(/<tag k="([^"]+)" v="([^"]+)"\/>/g), match => match.slice(1)))
  assert.equal(tags.barrier, 'bollard')
  const routeTags = ways.get(a.osm)
  const entry = orient(a, nodeXY(from), origin)
  const exit = orient(b, origin, nodeXY(to))
  const backwards = unit(difference(entry.at(-2), origin))
  const forwards = unit(difference(exit[1], origin))
  const [x, y] = unit(difference(forwards, backwards))
  const left = [-y, x]
  const normals = [left, [-left[0], -left[1]]]
  assert(distance(entry.at(-2), origin) >= station && distance(exit[1], origin) >= station)
  const before = at(origin, backwards, station)
  const after = at(origin, forwards, station)
  const sections = [-station, -1, -.5, 0, .5, 1, station].map(s => {
    const point = at(origin, s < 0 ? backwards : forwards, Math.abs(s))
    return {s, point, lados: normals.map((vector, i) => ({
      lado: sideNames[i],
      hastaColision: lateralLimit(point, vector, target => streets.free(...target)),
      hastaFinViarioLibre: lateralLimit(point, vector, usable)
    }))}
  })
  const sides = normals.map((vector, index) => {
    const lado = sideNames[index]
    const limit = Math.min(...sections.map(section => section.lados[index].hastaFinViarioLibre ?? searchLimit))
    for (let offset = minimumOffset; offset < limit; offset += .25) {
      const local = [before, at(before, vector, offset), at(origin, vector, offset), at(after, vector, offset), after]
      const xy = entry.slice(0, -1).concat(local, exit.slice(1))
      const clearance = Math.min(...xy.slice(1).map((point, i) => toSegment(origin, xy[i], point)))
      if (clearance < minimumOffset - 1e-8) continue
      const route = assay(`${id}-${lado}`, xy, a.acceso, a.acceso === 'estimado')
      if (!route) continue
      ensayos.push(route)
      return {lado, limit, offset, distanciaMinimaAlCentro: clearance, ensayo: route.id}
    }
    return {lado, limit, ensayo: null}
  })
  return {id, osm: a.osm, via: routeTags.name, lotes: [a.lote, b.lote],
    tramos: [a.id, b.id], desde: from, hasta: to, xy: origin,
    acceso: a.acceso, etiquetasNodo: tags, fechaEdicionNodo: node.match(/timestamp="([^"]+)"/)[1],
    etiquetasVia: {highway: routeTags.highway, access: routeTags.access ?? null,
      foot: routeTags.foot ?? null, motor_vehicle: routeTags.motor_vehicle ?? null, oneway: routeTags.oneway ?? null},
    libreEnBase: Boolean(baseGrid[cell(origin)]), libreEnJuego: streets.free(...origin),
    codigoPavimento: pavement(origin), secciones: sections, lados: sides}
})
assert.equal(bolardos.length, 2)

const lleida = bolardos.find(barrier => barrier.id === 'N6093975978')
assert(lleida && lleida.lados.some(side => side.ensayo))
const [adjacent] = lleida.tramos.map(id => axes.get(id))
const crossing = nodes.get(lleida.desde)
assert.equal(crossing.Clase, 'entre lotes')
const other = axes.get(crossing.Tramos.split(',').find(id => id !== adjacent.id))
assert.equal(other.osm, lleida.osm)
assert.equal(other.acceso, adjacent.acceso)
const seam = nodeXY(crossing.ID)
const head = orient(other, nodeXY('N1140773745'), seam)
const tail = orient(adjacent, seam, lleida.xy)
const stop = at(lleida.xy, unit(difference(tail.at(-2), lleida.xy)), station)
const enlace = assay('lleida-T1910-T1909', head.concat(tail.slice(1, -1), [stop]), adjacent.acceso, true)
assert(enlace)
ensayos.push(enlace)

const output = {resolucionRejilla: .25, pasoMaximo: stepLimit, radioExclusionAnalitico: minimumOffset,
  alcanceSeccion: searchLimit, bolardos,
  enlace: {id: enlace.id, lotes: [other.lote, adjacent.lote], tramos: [other.id, adjacent.id],
    nodo: crossing.ID, xy: seam, distanciaNodoBolardo: tail.slice(1).reduce((sum, p, i) => sum + distance(p, tail[i]), 0)},
  ensayos}
writeFileSync(path('bolardos', 'json'), JSON.stringify(output, null, 2) + '\n')
for (const barrier of bolardos) console.log(barrier.id, barrier.via, barrier.acceso, barrier.lados)
for (const route of ensayos) console.log(route.id, route.a.steps, route.b.steps, route.a.metres)
