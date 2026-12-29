// Ejecutar desde la raíz después de portales_b01.py. No cambia la guía instalada.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {readFileSync, writeFileSync} from 'node:fs'
import {dist, file, inside, json, origen, project, run, streets} from './accesos_b01.mjs'
import {routeB01} from './guia_interior_b01.mjs'

const read = name => readFileSync(file(name), 'utf8').replace(/^\uFEFF/, '').trim().split(/\r?\n/)
const tests = 'explora/pruebas/'
const tramos = json(tests + 'tramos-b01.json').filter(t => t.acceso === 'restringido')
const barriers = read(tests + 'nodos-b01.csv').slice(1).map(l => l.split(';'))
  .filter(r => r[6]).map(r => [+r[3], +r[4]])
assert.equal(tramos.length, 34)
assert.equal(barriers.length, 2)
const positions = json(tests + 'portales-b01.json')
const previous = json(tests + 'accesos-b01.json')
const fronts = read('fachadas/Frentes.csv').slice(1).map(l => l.split(';'))
const cases = positions.filter(r => r.conteos[10] === 1 && r.candidatos[0].destino_m > 3)
assert.deepEqual(cases.map(r => r.ficha), ['A-36', 'A-37', 'A-59', 'A-72', 'A-75'])

function python(code, data) {
  return JSON.parse(execFileSync('python', ['-B', '-c', code],
    {input:JSON.stringify(data), encoding:'utf8', cwd:file('./')}))
}

// Leer únicamente los cinco nodos de interés sin modificar el inventario.
const nodes = python(`
import json,sys,xml.etree.ElementTree as ET
sys.path.insert(0,'app/proyecto/geodatos/lib')
from pyproj import Transformer
import numpy as np
ids=set(json.load(sys.stdin))
atlas=json.load(open('atlas/datos/atlas.json',encoding='utf8'))
project=Transformer.from_crs(4326,25831,always_xy=True).transform
nodes={}
for n in ET.parse('app/proyecto/geodatos/centro.osm').getroot().findall('node'):
 if n.get('id') not in ids: continue
 p=(np.array(project(float(n.get('lon')), float(n.get('lat'))))-atlas['origin'])@atlas['inv']
 nodes[n.get('id')]=p.tolist()
assert set(nodes)==ids
print(json.dumps(nodes))
`, cases.map(r=>r.candidatos[0].id))

// Excluir celdas que puedan tocar la banda de 1 m, incluida la semidiagonal.
const index = (x,y) => (1000 + Math.round(y*4))*3601 + 2400 + Math.round(x*4)
const blocked = new Set()
function block(a,b) {
  const margin = 1 + Math.SQRT2/8
  for(let i=Math.ceil(4*(Math.min(a[0],b[0])-margin)); i<=4*(Math.max(a[0],b[0])+margin); i++){
    for(let j=Math.ceil(4*(Math.min(a[1],b[1])-margin)); j<=4*(Math.max(a[1],b[1])+margin); j++){
      const p=[i/4,j/4]
      if(dist(p,project(p,a,b)) <= margin) blocked.add(index(...p))
    }
  }
}
for(const {xy} of tramos) xy.slice(1).forEach((p,i)=>block(xy[i],p))
for(const p of barriers) block(p,p)
const grid = {free:(x,y)=>y>=-250 && streets.free(x,y) && !blocked.has(index(x,y))}
// El punto inicial de la plaza queda fuera de pav. Limitar la excepción a 1 m.
const paved = {free:(x,y)=>grid.free(x,y) && (streets.pav[index(x,y)] ||
  Math.hypot(x-origen[0],y-origen[1])<=1)}
const point = ([x,y])=>({x,y})
const results = []
for(const r of cases) {
  const node = r.candidatos[0], target=nodes[node.id]
  const before=previous.find(row=>row.ref===r.ref && row.portal===r.portal)
  assert(Math.abs(dist(before.destino,target)-node.destino_m)<1e-4)
  assert(inside(...target))
  const options=fronts.filter(f=>f[0]===r.ref).map(f=>{
    const [x,y,dx,dy,,width]=f.slice(2).map(Number)
    const q=project(target,[x-dy*width/2,y+dx*width/2],[x+dy*width/2,y-dx*width/2])
    return {q,dx,dy,gap:dist(target,q)}
  }).sort((a,b)=>a.gap-b.gap)
  const {q,dx,dy,gap}=options[0]
  const end=[q[0]+1.5*dx,q[1]+1.5*dy]
  const info={ficha:r.ficha,tipo:r.tipo,nodo:node.id,anterior:node.destino_m,
    nodoFrente:gap,objetivo:end,distancia:dist(end,target)}
  assert(info.distancia < info.anterior)
  const route=routeB01(paved,point(origen),point(end))
  assert(route,r.ficha)
  const xy=route.corners.map(p=>[p.x,p.y])
  assert.deepEqual(xy[0],origen)
  assert.deepEqual(xy.at(-1),end)
  const p=point(origen)
  const a=run(p,xy,true)
  assert(a && a.choques===0 && a.exterior===0 && dist([p.x,p.y],end)<1e-8)
  const b=run(p,xy.toReversed(),true)
  assert(b && b.choques===0 && b.exterior===0 && dist([p.x,p.y],origen)<1e-8)
  assert(a.fuera < 1.1 && b.fuera < 1.1 && gap < .02 && info.distancia < 1.52)
  results.push({...info,estado:'ida y vuelta',xy,a,b})
}

// Verificación geométrica independiente de las polilíneas completas.
const checks=python(`
import json,sys
sys.path.insert(0,'app/proyecto/geodatos/lib')
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
data=json.load(sys.stdin)
boundary=Polygon(json.load(open('explora/datos/perimetro-b01.json')))
avoid=unary_union([LineString(t['xy']) for t in data['tramos']]+[Point(p) for p in data['barriers']])
checks={}
for r in data['results']:
 line=LineString(r['xy'])
 assert boundary.contains(line) and line.distance(avoid)>1
 checks[r['ficha']]=[line.distance(boundary.boundary),line.distance(avoid)]
print(json.dumps(checks))
`,{results,tramos,barriers})
for (const r of results) {
  r.margenB01=checks[r.ficha][0]
  r.margenRestricciones=checks[r.ficha][1]
  console.log(r.ficha,r.estado,r.anterior,r.nodoFrente,r.distancia,r.a.metros,r.a.fuera,r.b.fuera,r.margenB01,r.margenRestricciones)
}
writeFileSync(file(tests+'aproximaciones-portales-b01.json'),JSON.stringify(results,null,2)+'\n')
