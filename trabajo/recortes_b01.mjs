import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {walk} from '../app/proyecto/src/ciudad.js'
import {streets, origen, json, dist, file, inside} from './accesos_b01.mjs'

const root = 'explora/pruebas/'
const stepLength = .05
const controllerLimit = .08
const point = ([x, y]) => ({x, y})
const coords = ({x, y}) => [x, y]
const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]
const free = (x, y) => streets.free(x, y)
const originalClear = streets.clear.bind(streets)
const destinations = new Map(json('explora/datos/puntos.json')
  .filter(p => p.lot.startsWith('B01-')).map(p => [p.lot, p.walk.slice(0, 2)]))
const reference = json(root + 'guia-lotes-b01.json')

// Los lados de las celdas que usa Math.round caen a medio intervalo
// entre centros. Al sur de la costura, el intervalo es de 50 cm.
function crossings(a, b) {
  const cuts = [0, 1]
  if ((a[1] < -250) !== (b[1] < -250)) cuts.push((-250 - a[1]) / (b[1] - a[1]))
  const regions = cuts.toSorted((u, v) => u - v)
  for (let i = 1; i < regions.length; i++) {
    const lo = regions[i - 1]
    const hi = regions[i]
    const spacing = mix(a, b, (lo + hi) / 2)[1] < -250 ? .5 : .25
    for (let dim = 0; dim < 2; dim++) {
      const d = b[dim] - a[dim]
      if (!d) continue
      const start = a[dim] + d * lo
      const end = a[dim] + d * hi
      const first = Math.ceil(Math.min(start, end) / spacing - .5)
      const last = Math.floor(Math.max(start, end) / spacing - .5)
      for (let k = first; k <= last; k++) {
        const t = ((k + .5) * spacing - a[dim]) / d
        if (t > lo && t < hi) cuts.push(t)
      }
    }
  }
  if ((a[0] <= -359.5) !== (b[0] <= -359.5)) cuts.push((-359.5 - a[0]) / (b[0] - a[0]))
  return [...new Set(cuts)].sort((u, v) => u - v)
}

function occupied(a, b) {
  // Dominio de las rutas examinadas, lejos del obstáculo circular del litoral.
  assert([a, b].every(([x, y]) => x > -599 && x < 298 && y > -400 && y < 648))
  const hits = []
  const cuts = crossings(a, b)
  const length = dist(a, b)
  for (const [index, t] of cuts.entries()) {
    const boundary = mix(a, b, t)
    if (!free(...boundary)) hits.push({de: t * length, a: t * length, punto: boundary})
    if (index === cuts.length - 1) continue
    const next = cuts[index + 1]
    const center = mix(a, b, (t + next) / 2)
    if (!free(...center)) hits.push({de: t * length, a: next * length, punto: center})
  }
  return hits
}

function advance(player, end, grid, maxStep) {
  const step = Math.min(maxStep, Math.hypot(end[0] - player.x, end[1] - player.y))
  const moved = walk(grid, player, Math.atan2(end[0] - player.x, player.y - end[1]), 1, 0, step)
  return {step, moved}
}

function followsSegment(a, b, maxStep) {
  const player = point(a)
  while (dist(coords(player), b) > 1e-8) {
    const {step, moved} = advance(player, b, streets, maxStep)
    if (moved < step - 1e-10) return false
  }
  return true
}

function measure(player, path, maxStep = stepLength) {
  const cuts = []
  let blocked = []
  const grid = {free(x, y) {
    const pass = free(x, y)
    if (!pass) blocked.push([x, y])
    return pass
  }}
  let steps = 0
  let metres = 0
  let outside = 0
  let jump = 0
  let z = streets.height(player.x, player.y)
  assert(free(player.x, player.y) && Number.isFinite(z) && dist(coords(player), path[0]) < 1e-8)
  for (let i = 1; i < path.length; i++) {
    const goal = path[i]
    while (dist(coords(player), goal) > 1e-8) {
      const start = coords(player)
      blocked = []
      const {step, moved} = advance(player, goal, grid, maxStep)
      steps++
      metres += moved
      if (!inside(player.x, player.y)) outside += moved
      if (moved < step - 1e-10) {
        assert(blocked.length)
        cuts.push({segmento: i, paso: steps, inicio: start, fin: coords(player), ocupados: blocked,
          solicitado: step, recorrido: moved})
      }
      if (moved < 1e-10) return {steps, metres, outside, jump, cuts, completa: false}
      const h = streets.height(player.x, player.y)
      assert(free(player.x, player.y) && Number.isFinite(h))
      jump = Math.max(jump, Math.abs(z - h))
      z = h
    }
  }
  return {steps, metres, outside, jump, cuts, completa: true}
}

function roundTrip(xy, maxStep = stepLength) {
  const player = point(xy[0])
  const ida = measure(player, xy, maxStep)
  const vuelta = ida.completa ? measure(player, xy.toReversed(), maxStep) : null
  return {ida, vuelta, errorRegreso: dist(coords(player), xy[0])}
}

function test(mode, clear, id) {
  streets.clear = clear
  const proposal = streets.route(point(origen), point(destinations.get(id)))
  if (!proposal) return {mode, sinRuta: true}
  const xy = proposal.corners.map(coords)
  return {mode, xy, metres: proposal.length, errorLlegada: dist(xy.at(-1), destinations.get(id)),
    pasos5cm: roundTrip(xy), pasos8cm: roundTrip(xy, controllerLimit)}
}

const exactClear = (a, b) => occupied(coords(a), coords(b)).length === 0
const movementClear = (a, b) => exactClear(a, b) &&
  [stepLength, controllerLimit].every(step => followsSegment(coords(a), coords(b), step) && followsSegment(coords(b), coords(a), step))

// walk modifica X antes de Y. Con el punto anterior todavía en su fila,
// la X intermedia pertenece al intervalo que cubren estas dos líneas
// límite. Se truncarán en la X del extremo para que no rebasen el segmento.
function sweptClear(a, b) {
  if (!exactClear(a, b)) return false
  if (a.x === b.x || a.y === b.y) return true
  const start = coords(a)
  const end = coords(b)
  const fraction = Math.min(controllerLimit / dist(start, end), 1)
  // La banda mide como máximo 16 cm de ancho. Cada celda mide como
  // mínimo 25 cm: en una fila, las dos líneas límite cubren sus columnas.
  for (const [from, to] of [[start, end], [end, start]]) {
    const bend = mix(from, to, 1 - fraction)
    const boundary = [[mix(from, to, fraction)[0], from[1]], [to[0], bend[1]], to]
    if (boundary.slice(1).some((p, i) => occupied(boundary[i], p).length)) return false
  }
  return true
}

const results = []
for (const row of reference) {
  const original = test('muestreo', originalClear, row.id)
  assert.deepEqual(original.xy, row.xy)
  for (const sense of ['ida', 'vuelta']) {
    const actual = original.pasos5cm[sense]
    assert.ok(actual.completa)
    assert.equal(actual.steps, row[sense].pasos)
    assert.equal(actual.cuts.length, row[sense].choques)
    assert(Math.abs(actual.metres - row[sense].metros) < 1e-8)
  }
  const evidence = []
  for (const [sense, line] of [['ida', original.xy], ['vuelta', original.xy.toReversed()]]) {
    const cuts = original.pasos5cm[sense].cuts
    for (const i of new Set(cuts.map(cut => cut.segmento))) {
      const [a, b] = [line[i - 1], line[i]]
      assert(originalClear(point(a), point(b)))
      const intersections = occupied(a, b)
      evidence.push({sentido: sense, segmento: i, desde: a, hasta: b, longitud: dist(a, b),
        muestreo: dist(a, b) / Math.ceil(12 * dist(a, b)), intersecciones: intersections,
        recortes: cuts.filter(cut => cut.segmento === i)})
    }
  }
  const swept = test('celdas-y-banda', sweptClear, row.id)
  assert(swept.xy.every((p, i) => !i || sweptClear(point(swept.xy[i - 1]), point(p))))
  const stress = [.031, .046, .059, .067, .079].map(step => {
    const {ida, vuelta} = roundTrip(swept.xy, step)
    assert(ida.completa && vuelta?.completa && !ida.cuts.length && !vuelta.cuts.length)
    return {step, ida: ida.steps, vuelta: vuelta.steps}
  })
  results.push({id: row.id, evidence, modos: [original, test('celdas', exactClear, row.id),
    test('celdas-y-marcha', movementClear, row.id), {...swept, stress}]})
}
streets.clear = originalClear

assert.equal(results.length, 13)
assert.equal(results.filter(row => row.evidence.length).length, 7)
writeFileSync(file(root + 'recortes-b01.json'), JSON.stringify(results, null, 2) + '\n')
for (const row of results) {
  const format = test => test.sinRuta ? 'Sin ruta' : [test.xy.length, ...['pasos5cm', 'pasos8cm'].map(key =>
    [test[key].ida.cuts.length, test[key].vuelta?.cuts.length].join('/'))].join(' ')
  console.log(row.id, ...row.modos.map(format), 'intersecciones', row.evidence.map(e => e.intersecciones.length).join('/'))
}
