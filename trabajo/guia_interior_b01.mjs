import ring from '../explora/datos/perimetro-b01.json' with {type: 'json'}

const stepLimit = .08
const near = 1.5
const guideTolerance = .25
const coastSeam = -250
const edges = ring.slice(1).map(([x, y], i) => {
  const [u, v] = ring[i]
  return {x, y, u, v, left: Math.min(x, u), right: Math.max(x, u),
    bottom: Math.min(y, v), top: Math.max(y, v)}
})
const extent = [
  Math.min(...edges.map(e => e.left)), Math.min(...edges.map(e => e.bottom)),
  Math.max(...edges.map(e => e.right)), Math.max(...edges.map(e => e.top))
]
const caches = new WeakMap()
const routeOwners = new WeakMap()
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y)
const mix = (a, b, t) => ({x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t})

function proposal(streets, corners, length) {
  const route = {corners, length}
  routeOwners.set(route, streets)
  return route
}

function scanline(value, vertical = false) {
  const cuts = []
  for (const {x, y, u, v} of edges) {
    const [a, b, c, d] = vertical ? [x, u, y, v] : [y, v, x, u]
    if ((a > value) !== (b > value)) cuts.push(c + (value - a) * (d - c) / (b - a))
  }
  return cuts.sort((a, b) => a - b)
}

function withinInterval(cuts, lo, hi = lo) {
  for (let i = 0; i < cuts.length; i += 2) {
    if (cuts[i] < lo && hi < cuts[i + 1]) return true
  }
  return false
}

export function insideB01(x, y) {
  return withinInterval(scanline(y), x)
}

function crossesBoundary(a, b) {
  const left = Math.min(a.x, b.x)
  const right = Math.max(a.x, b.x)
  const bottom = Math.min(a.y, b.y)
  const top = Math.max(a.y, b.y)
  const dx = b.x - a.x
  const dy = b.y - a.y
  return edges.some(e => {
    if (right < e.left || left > e.right || top < e.bottom || bottom > e.top) return false
    const cx = e.u - e.x
    const cy = e.v - e.y
    const p = dx * (e.y - a.y) - dy * (e.x - a.x)
    const q = dx * (e.v - a.y) - dy * (e.u - a.x)
    const r = cx * (a.y - e.y) - cy * (a.x - e.x)
    const s = cx * (b.y - e.y) - cy * (b.x - e.x)
    return p * q <= 0 && r * s <= 0
  })
}

function lineIsFree(streets, a, b) {
  const {x, y} = a
  const dx = b.x - x
  const dy = b.y - y
  const cuts = [0, 1]
  if ((y < coastSeam) !== (b.y < coastSeam)) cuts.splice(1, 0, (coastSeam - y) / dy)
  const regions = cuts.slice()
  const addCuts = (p, d, lo, hi, spacing) => {
    if (!d) return
    const from = p + d * lo
    const to = p + d * hi
    const first = Math.ceil(Math.min(from, to) / spacing - .5)
    const last = Math.floor(Math.max(from, to) / spacing - .5)
    for (let k = first; k <= last; k++) {
      const t = ((k + .5) * spacing - p) / d
      if (t > lo && t < hi) cuts.push(t)
    }
  }
  for (let i = 1; i < regions.length; i++) {
    const lo = regions[i - 1]
    const hi = regions[i]
    const spacing = y + dy * (lo + hi) / 2 < coastSeam ? .5 : .25
    addCuts(x, dx, lo, hi, spacing)
    addCuts(y, dy, lo, hi, spacing)
  }
  // El borde occidental de la rejilla litoral no coincide con un borde de celda.
  if ((x <= -359.5) !== (b.x <= -359.5)) cuts.push((-359.5 - x) / dx)
  cuts.sort((u, v) => u - v)
  for (let i = 0; i < cuts.length; i++) {
    const t = cuts[i]
    if (!streets.free(x + dx * t, y + dy * t)) return false
    if (i > 0) {
      const m = (cuts[i - 1] + t) / 2
      if (!streets.free(x + dx * m, y + dy * m)) return false
    }
  }
  return true
}

function safeSegment(streets, a, b) {
  const safeLine = (p, q) => !crossesBoundary(p, q) && lineIsFree(streets, p, q)
  if (!safeLine(a, b)) return false
  if (a.x === b.x || a.y === b.y) return true
  // walk aplica X antes de Y. Los extremos de su banda horizontal, de
  // hasta 16 cm entre ambos sentidos, cubren las columnas de cada fila.
  const fraction = Math.min(stepLimit / dist(a, b), 1)
  for (const [from, to] of [[a, b], [b, a]]) {
    const low = {x: mix(from, to, fraction).x, y: from.y}
    const high = {x: to.x, y: mix(from, to, 1 - fraction).y}
    if (!safeLine(from, low) || !safeLine(low, high) || !safeLine(high, to)) return false
  }
  return true
}

function gridFor(streets, step) {
  const x0 = Math.floor(extent[0] / step) * step
  const y0 = Math.floor(extent[1] / step) * step
  const width = Math.ceil((extent[2] - x0) / step) + 1
  const height = Math.ceil((extent[3] - y0) / step) + 1
  const size = width * height
  const area = new Uint8Array(size)
  const graph = new Uint8Array(size)
  const rows = Array.from({length: height}, (_, y) => scanline(y0 + y * step))
  const columns = Array.from({length: width}, (_, x) => scanline(x0 + x * step, true))
  for (let j = 0; j < height; j++) {
    const y = y0 + j * step
    const cuts = rows[j]
    for (let i = 0; i < cuts.length; i += 2) {
      const from = Math.floor((cuts[i] - x0) / step) + 1
      const to = Math.ceil((cuts[i + 1] - x0) / step)
      for (let k = from; k < to; k++) {
        if (streets.free(x0 + k * step, y)) area[j * width + k] = 1
      }
    }
  }
  // Cada vecino es axial. Con paso de 50 cm, la muestra intermedia a 25 cm
  // cubre la celda entre los dos extremos y la transición de la costa.
  const half = step / 2
  for (let j = 0; j < height; j++) {
    const y = y0 + j * step
    const cuts = rows[j]
    for (let k = 0; k < width; k++) {
      const index = j * width + k
      if (!area[index]) continue
      const x = x0 + k * step
      if (k + 1 < width && area[index + 1] && withinInterval(cuts, x, x + step) && streets.free(x + half, y)) {
        graph[index] |= 1
        graph[index + 1] |= 2
      }
      if (j + 1 < height && area[index + width] && withinInterval(columns[k], y, y + step) && streets.free(x, y + half)) {
        graph[index] |= 4
        graph[index + width] |= 8
      }
    }
  }
  return {x0, y0, width, height, step, graph, dirs: [1, -1, width, -width],
    parent: new Uint8Array(size), queue: new Int32Array(size), end: null}
}

function gridPoint(grid, index) {
  return {x: grid.x0 + (index % grid.width) * grid.step,
    y: grid.y0 + Math.floor(index / grid.width) * grid.step}
}

function connect(streets, grid, p) {
  const i = Math.round((p.x - grid.x0) / grid.step)
  const j = Math.round((p.y - grid.y0) / grid.step)
  const radius = Math.ceil(near / grid.step)
  const found = []
  for (let y = Math.max(0, j - radius); y <= Math.min(grid.height - 1, j + radius); y++) {
    for (let x = Math.max(0, i - radius); x <= Math.min(grid.width - 1, i + radius); x++) {
      const index = y * grid.width + x
      if (!grid.graph[index]) continue
      const q = gridPoint(grid, index)
      const metres = dist(p, q)
      if (metres <= near && safeSegment(streets, p, q)) found.push({index, metres})
    }
  }
  return found.sort((a, b) => a.metres - b.metres)
}

function prepare(streets, grid, end) {
  if (grid.end?.x === end.x && grid.end?.y === end.y) return
  const {parent, queue, graph, dirs} = grid
  parent.fill(0)
  const seeds = connect(streets, grid, end)
  let size = 0
  for (const {index} of seeds) {
    queue[size++] = index
    parent[index] = 5
  }
  for (let i = 0; i < size; i++) {
    const index = queue[i]
    const links = graph[index]
    for (let k = 0; k < dirs.length; k++) {
      if (!(links & (1 << k))) continue
      const other = index + dirs[k]
      if (parent[other]) continue
      parent[other] = (k ^ 1) + 1
      queue[size++] = other
    }
  }
  grid.end = {x: end.x, y: end.y}
}

function fromGrid(streets, grid, start, end) {
  prepare(streets, grid, end)
  const from = connect(streets, grid, start).find(candidate => grid.parent[candidate.index])
  if (!from) return null
  const path = [start]
  let index = from.index
  while (true) {
    const p = gridPoint(grid, index)
    if (dist(path.at(-1), p) > 0) path.push(p)
    const move = grid.parent[index]
    if (move === 5) break
    index += grid.dirs[move - 1]
  }
  if (dist(path.at(-1), end) > 0) path.push(end)
  const corners = [start]
  let length = 0
  for (let i = 0; i < path.length - 1;) {
    let j = Math.min(path.length - 1, i + Math.round(55 / grid.step))
    while (!safeSegment(streets, path[i], path[j])) {
      if (j === i + 1) return null
      j -= Math.max(1, Math.floor((j - i) / 6))
    }
    length += dist(path[i], path[j])
    corners.push(path[j])
    i = j
  }
  return proposal(streets, corners, length)
}

function trimFirstSegment(streets, start, end, previous) {
  // Solo se conserva una cola ya comprobada sobre esta misma rejilla.
  if (routeOwners.get(previous) !== streets) return null
  const {corners, length} = previous
  const [a, b] = corners
  if (!b || dist(corners.at(-1), end) !== 0) return null
  const dx = b.x - a.x
  const dy = b.y - a.y
  const fraction = ((start.x - a.x) * dx + (start.y - a.y) * dy) / (dx * dx + dy * dy)
  if (!(fraction > 0 && fraction <= 1) || dist(start, mix(a, b, fraction)) > guideTolerance) return null
  const remaining = dist(start, b)
  const oldSegment = dist(a, b)
  if (remaining >= oldSegment || !safeSegment(streets, start, b)) return null
  const suffix = corners.slice(remaining ? 1 : 2)
  return proposal(streets, [start, ...suffix], length - oldSegment + remaining)
}

/** Propuesta por B01 con los extremos exactos y la rejilla de Explora. */
export function routeB01(streets, start, end, previous) {
  if (![start, end].every(p => insideB01(p.x, p.y) && streets.free(p.x, p.y))) return null
  const a = {x: start.x, y: start.y}
  const b = {x: end.x, y: end.y}
  const remaining = trimFirstSegment(streets, a, b, previous)
  if (remaining) return remaining
  const length = dist(a, b)
  if (length <= 55 && safeSegment(streets, a, b)) return proposal(streets, length ? [a, b] : [a], length)
  let grids = caches.get(streets)
  if (!grids) {
    grids = new Map()
    caches.set(streets, grids)
  }
  for (const step of [.5, .25]) {
    if (!grids.has(step)) grids.set(step, gridFor(streets, step))
    const route = fromGrid(streets, grids.get(step), a, b)
    if (route) return route
  }
  return null
}
