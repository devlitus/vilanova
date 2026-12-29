import assert from 'node:assert/strict'
import {walk} from '../app/proyecto/src/ciudad.js'
import {insideB01, routeB01} from './guia_interior_b01.mjs'
import {inside, json, origen, streets} from './accesos_b01.mjs'

const start = {x: origen[0], y: origen[1]}
const lots = json('explora/datos/puntos.json').filter(p => p.lot.startsWith('B01-'))
const sizes = [.031, .046, .05, .059, .067, .079, .08]
const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y)
const grid = {free(x, y) {
  assert(inside(x, y) && insideB01(x, y) && streets.free(x, y), `Paso ocupado o exterior en ${x}, ${y}`)
  return true
}}

let steps = 0
let trips = 0
let updates = 0

function advance(player, end, size) {
  const step = Math.min(size, distance(player, end))
  const yaw = Math.atan2(end.x - player.x, player.y - end.y)
  const moved = walk(grid, player, yaw, 1, 0, step)
  assert(Math.abs(moved - step) < 1e-10)
  assert(Number.isFinite(streets.height(player.x, player.y)))
  steps++
  return moved
}

function follow(player, corners, size) {
  assert(distance(player, corners[0]) < 1e-8)
  for (const end of corners.slice(1)) {
    while (distance(player, end) > 1e-8) advance(player, end, size)
  }
  assert(distance(player, corners.at(-1)) < 1e-8)
  trips++
}

function checkTrim(previous, route, metres, id, firstKept = 1) {
  assert(route, id)
  assert.deepEqual(route.corners.slice(1), previous.corners.slice(firstKept), id)
  assert(route.length < previous.length, id)
  assert(Math.abs(previous.length - route.length - metres) < 1e-8, id)
}

for (const {lot, walk: target} of lots) {
  const end = {x: target[0], y: target[1]}
  const initial = routeB01(streets, start, end)
  assert(initial, lot)
  assert.deepEqual(initial.corners[0], start)
  assert.deepEqual(initial.corners.at(-1), end)
  for (const size of sizes) {
    const player = {...start}
    follow(player, initial.corners, size)
    follow(player, initial.corners.toReversed(), size)
  }

  // Reproduce el avance de dos segundos a 2 m/s y el umbral de guía de 0,8 m.
  const player = {...start}
  let route = initial
  let ticks = 0
  let total = 0
  while (total < 4 - 1e-8) {
    const moved = advance(player, route.corners[1], Math.min(.05, 4 - total))
    total += moved
    ticks += moved
    if (ticks <= .8) continue
    const original = JSON.stringify(route)
    const next = routeB01(streets, player, end, route)
    checkTrim(route, next, ticks, lot)
    assert.deepEqual(next.corners[0], player)
    assert.equal(JSON.stringify(route), original)
    route = next
    ticks = 0
    updates++
  }
  assert(Math.ceil(route.length) < Math.ceil(initial.length), lot)

  const firstCorner = initial.corners[1]
  const atCorner = routeB01(streets, firstCorner, end, initial)
  const firstLength = distance(start, firstCorner)
  checkTrim(initial, atCorner, firstLength, lot, 2)
  assert.deepEqual(atCorner.corners[0], firstCorner)

  // Un avance paralelo a 10 cm de la línea mantiene la cola si puede
  // enlazar con el primer vértice por una banda libre.
  const ux = (firstCorner.x - start.x) / firstLength
  const uy = (firstCorner.y - start.y) / firstLength
  const nearby = {x: start.x + 2 * ux - .1 * uy, y: start.y + 2 * uy + .1 * ux}
  const nearRoute = routeB01(streets, nearby, end, initial)
  checkTrim(initial, nearRoute, firstLength - distance(nearby, firstCorner), lot)
  follow({...nearby}, nearRoute.corners, .08)

  const mid = initial.corners[Math.floor(initial.corners.length / 2)]
  const shifted = {x: mid.x + .01, y: mid.y - .01}
  const from = inside(shifted.x, shifted.y) && streets.free(shifted.x, shifted.y) ? shifted : mid
  const recalculated = routeB01(streets, from, end, initial)
  assert(recalculated, lot)
  assert.deepEqual(recalculated.corners[0], from)
  assert.deepEqual(recalculated.corners.at(-1), end)
  follow({...from}, recalculated.corners, .08)
  console.log(lot, `${Math.ceil(initial.length)} → ${Math.ceil(route.length)} m`)
}

assert.equal(lots.length, 13)
assert.equal(trips, 208)
assert(updates >= lots.length * 4)
console.log({lotes: lots.length, recorridos: trips, pasos: steps, actualizacionesGuia: updates})
