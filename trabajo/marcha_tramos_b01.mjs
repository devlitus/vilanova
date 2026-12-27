// Desde la raíz, con los datos locales de Explora y el inventario de tramos de B01.
import assert from 'node:assert/strict'
import {readFileSync, writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {distance, walk} from '../app/proyecto/src/ciudad.js'
import {Streets} from '../explora/src/rutas.js'

const file = path => new URL('../' + path, import.meta.url)
const read = path => JSON.parse(readFileSync(file(path), 'utf8').replace(/^\uFEFF/, ''))
const tramos = read('explora/pruebas/tramos-b01.json')
const atlas = read('atlas/datos/atlas.json')
const lots = new Set(tramos.map(t => t.lote))
assert.equal(new Set(tramos.map(t => t.id)).size, tramos.length)
assert.equal(atlas.zones.B01.rings.length, 1)
const ring = atlas.zones.B01.rings[0].map(([x,y]) => [0,1].map(i =>
  (x-atlas.origin[0])*atlas.inv[0][i] + (y-atlas.origin[1])*atlas.inv[1][i]))
function inB01({x,y}) {
  let inside = false
  for (let i=0, j=ring.length-1; i<ring.length; j=i++) {
    const [u,v] = ring[i], [s,t] = ring[j]
    if ((v>y)!==(t>y) && x < u+(s-u)*(y-v)/(t-v)) inside = !inside
  }
  return inside
}

// Misma rejilla, terrazas y cotas que en explora/taller/marcha-b01.mjs.
let streets
globalThis.window = {pack(id,meta,s) {
  const bin = gunzipSync(Buffer.from(s,'base64'))
  let off = 0
  streets = new Streets(meta.map(([,len]) => {
    const start = bin.byteOffset+off
    off += (len+3)&~3
    return bin.buffer.slice(start,start+len)
  }))
}}
await import('../explora/datos/negocios.js')
await import('../explora/datos/base.js')
const free = p => streets.free(p.x,p.y)
const point = ([x,y]) => ({x,y})
const xy = p => [p.x,p.y]
const length = line => line.slice(1).reduce((s,p,i) => s+distance(p,line[i]),0)
function toSegment(p,a,b) {
  const dx=b.x-a.x, dy=b.y-a.y
  const t=Math.max(0, Math.min(1, ((p.x-a.x)*dx+(p.y-a.y)*dy)/(dx*dx+dy*dy || 1)))
  return Math.hypot(p.x-a.x-t*dx,p.y-a.y-t*dy)
}

function run(line) {
  const p = {...line[0]}
  const r = {steps:0,hits:0,metres:0,deviation:0,first:[],jumpAt:[]}
  function finish(state) {
    return {...r,state,last:xy(p),error:distance(p,line.at(-1))}
  }
  if (!free(p)) return finish('Origen ocupado')
  let z = streets.height(p.x,p.y)
  assert(Number.isFinite(z))
  Object.assign(r,{low:z,high:z,start:z,end:z,jump:0})
  for (let i=1; i<line.length; i++) {
    const a=line[i-1], b=line[i]
    while (distance(p,b)>1e-8) {
      const {x,y}=p, step=Math.min(.05,distance(p,b))
      const moved=walk(streets,p,Math.atan2(b.x-x,y-b.y),1,0,step)
      r.steps++
      r.metres+=moved
      assert(free(p))
      r.end=streets.height(p.x,p.y)
      assert(Number.isFinite(r.end))
      r.low=Math.min(r.low,r.end)
      r.high=Math.max(r.high,r.end)
      if (Math.abs(r.end-z)>r.jump) {
        r.jump=Math.abs(r.end-z)
        r.jumpAt=xy(p)
      }
      z=r.end
      r.deviation=Math.max(r.deviation,toSegment(p,a,b))
      if (moved<step-1e-10 && ++r.hits===1) r.first=[x,y]
      if (moved<1e-10) return finish('Bloqueado')
    }
  }
  return finish(r.hits ? 'Deslizamiento' : 'Directo')
}
const both = line => [run(line),run(line.toReversed())]

// Medición geométrica independiente. Una cota interpolada detrás de un
// obstáculo no implica que se pueda llegar andando a la muestra.
function profile(line) {
  let samples=1, occupied=+!free(line[0]), jump=0, jumpAt=[]
  let z=streets.height(line[0].x,line[0].y)
  let low=z, high=z
  for (let i=1; i<line.length; i++) {
    const a=line[i-1], b=line[i], n=Math.ceil(distance(a,b)/.05)
    for (let j=1; j<=n; j++) {
      const x=a.x+(b.x-a.x)*j/n, y=a.y+(b.y-a.y)*j/n
      samples++
      if (!streets.free(x,y)) occupied++
      const next=streets.height(x,y)
      assert(Number.isFinite(next))
      if (Math.abs(next-z)>jump) {
        jump=Math.abs(next-z)
        jumpAt=[x,y]
      }
      low=Math.min(low,next)
      high=Math.max(high,next)
      z=next
    }
  }
  return [samples,occupied,low,high,jump,...pair(jumpAt)]
}

// Búsqueda ortogonal local. Streets.route podría conducir a otro barrio y
// redondea el destino. Aquí se conservan ambos extremos libres sin cambiarlos.
function alternative(line, radiusM) {
  const a=line[0], b=line.at(-1)
  const allowed = p => free(p) && inB01(p) &&
    line.some((v,i) => i>0 && toSegment(p,line[i-1],v)<=radiusM)
  function anchor(p) {
    let best=null, radius=free(p) ? .51 : Math.min(2,distance(a,b)/4)
    for (let i=Math.ceil(4*(p.x-radius)); i<=4*(p.x+radius); i++) {
      for (let j=Math.ceil(4*(p.y-radius)); j<=4*(p.y+radius); j++) {
        const q={x:i/4,y:j/4}, d=distance(p,q)
        if (d>radius || !allowed(q)) continue
        if (free(p) && both([p,q]).some(r => r.state!=='Directo')) continue
        best=q
        radius=d
      }
    }
    return best
  }
  const start=anchor(a), end=anchor(b)
  if (!start || !end) return null
  const key = p => p.x*16384+p.y
  const queue=[start], visited=new Set([key(start)])
  for (let i=0; i<queue.length; i++) {
    const p=queue[i]
    if (key(p)===key(end)) {
      // Solo se eliminan vértices colineales. Se vuelve a caminar el resultado.
      const path=[]
      for (let q=p; q; q=q.prev) {
        const u=path.at(-1),v=path.at(-2)
        if (v && ((v.x===u.x && u.x===q.x) || (v.y===u.y && u.y===q.y))) path.pop()
        path.push(point(xy(q)))
      }
      path.reverse()
      if (free(a)) path.unshift(a)
      if (free(b)) path.push(b)
      if (!length(path)) return null
      const tests=both(path)
      if (tests.some(r => r.state!=='Directo')) return null
      return {type:free(a)&&free(b) ? 'Desvío' : 'Aproximación',path,tests,radiusM}
    }
    for (const [dx,dy] of [[.25,0],[-.25,0],[0,.25],[0,-.25]]) {
      const q={x:p.x+dx,y:p.y+dy,prev:p}
      if (visited.has(key(q))) continue
      visited.add(key(q))
      if (allowed(q)) queue.push(q)
    }
  }
  return null
}

const rows=['Tramo;Lote;OSM;Acceso;Sentido;Prueba;Estado;Origen libre;Destino libre;Longitud m;Pasos;Pasos con colisión;Caminado m;Desviación máx del segmento m;Error final m;Z inicial;Z final;Z mín;Z máx;Salto máx m;X salto;Y salto;X primera colisión;Y primera colisión;X final;Y final']
const profiles=['Tramo;Lote;OSM;Acceso;Longitud m;Muestras;Ocupadas;Z mín;Z máx;Salto máx m;X salto;Y salto;Ida;Vuelta;Resultado']
const alternatives=[]
const count={}
const pair = ([x,y]) => [x,y]
function append(table,values) {
  assert.equal(values.length,table[0].split(';').length)
  table.push(values.map(v => typeof v==='number' && !Number.isInteger(v) ? v.toFixed(6) : v).join(';'))
}
function record(t,line,tests,kind) {
  tests.forEach((r,i) => {
    const start=line.at(i ? -1 : 0), end=line.at(i ? 0 : -1)
    const values=[t.id,t.lote,t.osm,t.acceso,i?'Vuelta':'Ida',kind,r.state,
      +free(start),+free(end),length(line),r.steps,r.hits,r.metres,r.deviation,
      r.error,r.start,r.end,r.low,r.high,r.jump,...pair(r.jumpAt),...pair(r.first),...r.last]
    append(rows,values)
  })
}
for (const t of tramos) {
  assert(t.lote.startsWith('B01-') && t.xy.every(p => p.length===2 && p.every(Number.isFinite)), t.id)
  const line=t.xy.map(point)
  assert(length(line)>0,t.id)
  const measured=profile(line)
  const tests=both(line)
  record(t,line,tests,'Eje')
  const clean=!measured[1] && tests.every(r => r.state==='Directo')
  const alt=clean ? null : alternative(line,4) ?? alternative(line,6)
  const label=clean ? 'Directo' : alt?.type ?? 'Sin alternativa local'
  count[label]=(count[label]||0)+1
  append(profiles,[t.id,t.lote,t.osm,t.acceso,length(line),...measured,...tests.map(r => r.state),label])
  if (alt) {
    alternatives.push({id:t.id,tipo:alt.type,radio:alt.radiusM,xy:alt.path.map(xy)})
    record(t,alt.path,alt.tests,alt.type)
  }
}
writeFileSync(file('explora/pruebas/marcha-tramos-b01.csv'),'\ufeff'+rows.join('\r\n')+'\r\n')
writeFileSync(file('explora/pruebas/perfiles-tramos-b01.csv'),'\ufeff'+profiles.join('\r\n')+'\r\n')
writeFileSync(file('explora/pruebas/alternativas-b01.json'),JSON.stringify(alternatives)+'\n')
console.log({tramos:tramos.length,lotes:lots.size,...count})
