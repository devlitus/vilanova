// Ejecutar en la raíz con Python, las bibliotecas geográficas locales y Node.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {writeFileSync} from 'node:fs'
import {file, json, run, streets, dist} from './accesos_b01.mjs'
import {routeB01} from './guia_interior_b01.mjs'

const tramos=json('explora/pruebas/tramos-b01.json')
const line=id=>tramos.find(r=>r.id==='B01-'+id).xy
const start=line('T2011-151043682-02')[0]
const end=line('T2011-802728495-01').at(-1)
const join=line('T2111-98003548-01').at(-1)
assert.deepEqual(join,line('T2111-98050245-01')[0])
const point=([x,y])=>({x,y})
const pavement={free:(x,y)=>streets.free(x,y) &&
  !!streets.pav[(1000+Math.round(y*4))*3601+2400+Math.round(x*4)]}
// Evitar un atajo por celdas libres sin constancia de calle. En Plaça Llarga
// la máscara viaria se interrumpe y se exige cobertura del polígono peatonal.
function plan(grid,a,b){
  const route=routeB01(grid,point(a),point(b))
  assert(route,'No hay conexión en el modelo actual')
  const path=route.corners.map(({x,y})=>[x,y])
  assert.deepEqual(path[0],a)
  assert.deepEqual(path.at(-1),b)
  return path
}
const road=plan(pavement,start,join)
const square=plan(streets,join,end)
const xy=[...road,...square.slice(1)]
const p=point(start)
function travel(path){
  const result=run(p,path)
  assert(result && !result.choques && !result.exterior)
  assert(dist([p.x,p.y],path.at(-1))<1e-8)
  return result
}
const ida=travel(xy),vuelta=travel(xy.toReversed())
const error=dist(start,[p.x,p.y])
assert.equal(travel(road).fuera,0)
assert.equal(travel(road.toReversed()).fuera,0)

// Mismo sistema de referencia que tramos_b01.py. Contrastar líneas completas.
const geometry=JSON.parse(execFileSync('python',['-X','utf8','-c',`
import json,sys
sys.path.insert(0,'app/proyecto/geodatos/lib')
from pyproj import Transformer
from shapely.geometry import Polygon,LineString
def read(name):
    with open(name+'.json',encoding='utf-8-sig') as f: return json.load(f)
data=json.load(sys.stdin)
atlas=read('atlas/datos/atlas')
project=Transformer.from_crs(4326,25831,always_xy=True).transform
def local(node):
    x,y=project(node['lon'],node['lat'])
    return [sum((z-atlas['origin'][j])*atlas['inv'][j][i]
                for j,z in enumerate((x,y))) for i in range(2)]
way=next(w for w in read('global/fuentes/ejes')['elements']
         if w['type']=='way' and w['id']==1137805255)
assert way['tags']['area']=='yes' and way['tags']['highway']=='pedestrian'
square=Polygon([local(n) for n in way['geometry']])
path=LineString(data['xy'])
ring=Polygon(read('explora/datos/perimetro-b01'))
restricted=[LineString(t['xy']) for t in read('explora/pruebas/tramos-b01')
            if t['acceso']=='restringido']
assert len(restricted)==34 and all(path.disjoint(t) for t in restricted)
assert ring.contains(path) and square.covers(LineString(data['square']))
print(json.dumps(dict(osm=way['id'],limite=ring.boundary.distance(path),
                      restringidos=len(restricted),distancia=min(path.distance(t) for t in restricted),
                      tramoPeatonal=LineString(data['square']).length)))
`],{input:JSON.stringify({xy,square}),encoding:'utf8'}))
const evidence={id:'rodeo-sant-antoni',xy,ida,vuelta,error,geometry}
writeFileSync(file('explora/pruebas/rodeo-sant-antoni-b01.json'),JSON.stringify(evidence,null,2))
console.log(evidence)
