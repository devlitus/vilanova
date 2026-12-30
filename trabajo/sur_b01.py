"""Ensayo de enlace de T2008 en los corredores de huecos_viales_b01.py."""
from collections import deque
import json
import subprocess

import huecos_viales_b01 as h
from tramos_b01 import read, root, sh, np, shape
from scipy.ndimage import binary_erosion
from shapely.ops import substring


def node(code, data=None):
    return subprocess.check_output(
        ['node', '--input-type=module', '-e', code], cwd=root,
        input=json.dumps(data).encode() if data is not None else None)


# Conservar los anchos y categorías empleados para el contraste anterior.
h.ways = {w['id']: w for w in read('global/fuentes/ejes.json')['elements'] if w['type'] == 'way'}
roads = {f['properties']['osm']: f['properties'] for f in read('global/datos/red.geojson')['features']}
segments = read('explora/pruebas/tramos-b01.json')
restricted = sh.union_all([sh.LineString(s['xy']) for s in segments if s['acceso'] == 'restringido'])
foot = h.corridors(segments, roads, 'peatonal')
estimated = h.corridors(segments, roads, 'estimado')
rambla = h.pedestrian(h.ways[680786862])
district = sh.Polygon(read('explora/datos/perimetro-b01.json'))
zone = sh.union_all([foot, estimated, rambla]).intersection(district)
lot, = [r for r in read('explora/pruebas/pavimento-b01.json') if r['id'] == 'B01-T2008']
path = sh.LineString(lot['xy'])
split = lot['ida']['huecos'][-1]['inicio']
prefix = list(substring(path, 0, split).coords)
previous = substring(path, split, path.length)
assert abs(previous.length - 95.65) < 1e-6 and lot['exclusion'] == 1.9
assert abs(previous.difference(zone).length - 14.047) < .001

# Buscar debajo de Y -250 m usando la rejilla litoral original de Explora.
# En esta ventana no se aplica el obstáculo circular situado en X 945,69.
xx = np.arange(-650, 50) / 10
yy = np.arange(-2930, -2500) / 10
window = sh.box(xx[0], yy[0], xx[-1], yy[-1])
assert window.distance(restricted) >= lot['exclusion']
sea = np.frombuffer(node("""
import {streets} from './trabajo/accesos_b01.mjs'
process.stdout.write(Buffer.from(streets.sea))
"""), dtype='uint8').reshape(-1, 3201)
rows = np.floor((yy + 2080) * 2 + .5).astype(int)
cols = np.floor((xx + 360) * 2 + .5).astype(int)
sh.prepare(zone)
free = sh.contains_xy(zone, xx[None, :], yy[:, None]) & (sea[rows[:, None], cols[None, :]] != 0)
facades = {}
for feature in read('atlas/datos/edificios.geojson')['features']:
    if feature['properties']['zona'] != 'B01':
        continue
    polygon = h.local(shape(feature['geometry']))
    if polygon.intersects(window):
        facades[feature['properties']['ref']] = polygon
buildings = sh.union_all(list(facades.values()))
free &= ~sh.intersects_xy(buildings, xx[None, :], yy[:, None])
corner = facades['3244610CF9634S']
assert abs(previous.intersection(corner).length - .109608) < .00001


def cell(point):
    return round((point[1] - yy[0]) * 10), round((point[0] - xx[0]) * 10)


start = cell(previous.coords[0])
end = cell(previous.coords[-1])
assert start[0] == len(yy) - 1
# Descartar cinco capas de nodos ortogonales para alejarse de bordes.
# El empalme entra verticalmente desde el borde norte de la ventana.
margin = 5
interior = binary_erosion(free, iterations=margin)
anchor = (start[0] - margin, start[1])
assert interior[anchor] and interior[end] and free[anchor[0]:, anchor[1]].all()
parent = {anchor: None}
queue = deque([anchor])
while queue and end not in parent:
    i, j = queue.popleft()
    for nxt in [(i-1, j), (i, j-1), (i+1, j), (i, j+1)]:
        if interior[nxt] and nxt not in parent:
            parent[nxt] = (i, j)
            queue.append(nxt)
assert end in parent
line = []
pos = end
while pos is not None:
    i, j = pos
    line.append((xx[j], yy[i]))
    pos = parent[pos]
line.append((prefix[-1][0], yy[anchor[0]]))
line.append(prefix[-1])
line.reverse()
south = sh.LineString(line).simplify(0)
assert sh.Point(south.coords[0]).distance(sh.Point(prefix[-1])) < 1e-8
assert south.coords[-1] == path.coords[-1]
total = sh.LineString(prefix[:-1] + list(south.coords))
assert district.covers(total) and total.distance(restricted) >= lot['exclusion']
assert zone.covers(south) and south.disjoint(buildings)
assert abs(total.length - split - south.length) < 1e-8
report = dict(id=lot['id'], xy=list(total.coords), sur=list(south.coords),
              inicio=split, metrosSur=south.length, margenB01=total.distance(district.boundary),
              margenRestricciones=total.distance(restricted), margenEdificiosSur=south.distance(buildings),
              margenEsquina=south.distance(corner), margenBandas=south.distance(zone.boundary),
              rambla=south.intersection(rambla).length,
              peatonal=south.difference(rambla).intersection(foot).length,
              estimado=south.difference(rambla).difference(foot).length)

# Validar con walk sobre la rejilla real en ambos sentidos, sin reiniciar.
runs = json.loads(node("""
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {run, dist, origen, json} from './trabajo/accesos_b01.mjs'
const {xy, sur, id}=JSON.parse(readFileSync(0,'utf8'))
const destination=json('explora/datos/puntos.json').find(t=>t.lot===id).walk.slice(0,2)
assert.deepEqual(xy[0],origen)
assert.deepEqual(xy.at(-1),destination)
function test(path){
  const player={x:path[0][0],y:path[0][1]}
  function travel(points){
    const r=run(player,points,true)
    assert(r && r.choques===0 && r.exterior===0)
    assert(dist([player.x,player.y],points.at(-1))<1e-8)
    return {steps:r.pasos,metres:r.metros,jump:r.salto,hits:r.choques}
  }
  const a=travel(path),b=travel(path.toReversed())
  return {a,b,error:dist([player.x,player.y],path[0])}
}
console.log(JSON.stringify({...test(xy),tramoSur:test(sur)}))
""", report))
report.update(runs)
for key in ('a', 'b'):
    assert abs(report[key]['metres'] - total.length) < 1e-6
    assert abs(report['tramoSur'][key]['metres'] - south.length) < 1e-6
(root/'explora/pruebas/sur-b01.json').write_text(json.dumps(report, allow_nan=False) + '\n', encoding='utf8')
print({k:v for k,v in report.items() if k not in ('xy', 'sur')})
