"""Mide la galería Diana y comprueba su rodeo exterior sin cambiar Explora."""
import base64
import csv
import gzip
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app/proyecto/geodatos/lib'))
import numpy as np
import shapely as sh
from pyproj import Transformer
from shapely.ops import substring

OUT = ROOT / 'explora/pruebas'
WAY = 699239568


def read(name):
    return json.loads((ROOT / name).read_bytes())


def rows(name):
    with (ROOT / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter=';'))


def local(geometry):
    utm = sh.transform(geometry, project, interleaved=False)
    return sh.transform(utm, lambda points: (points - atlas['origin']) @ atlas['inv'])


def meet_grid(line):
    # Streets.free redondea al cuarto de metro más próximo. Cada intervalo
    # abierto entre dos bisectrices de celdas cae en una sola celda.
    events = {0., line.length}
    for a, b in zip(line.coords, list(line.coords)[1:]):
        events.add(line.project(sh.Point(a)))
        for u, v in zip(a, b):
            low, high = sorted([u, v])
            for i in range(int(np.floor(low * 4)), int(np.ceil(high * 4))):
                cut = (i + .5) / 4
                if low < cut < high:
                    p = np.array(a) + (np.array(b) - a) * ((cut - u) / (v - u))
                    events.add(line.project(sh.Point(p)))
    return sorted(events)


def mesh_walls(line):
    # En el paquete, cada pared vertical se proyecta en una arista XY.
    text = (ROOT / 'explora/datos/barrio.js').read_text('utf8')
    _, meta, blob = json.loads('[' + text.removeprefix('window.pack(').removesuffix(')') + ']')
    data = gzip.decompress(base64.b64decode(blob))
    off, hits = 0, {}
    x0, y0, x1, y1 = line.bounds
    for label, n, m, kind in meta:
        assert kind == 1
        v = np.frombuffer(data, '<f4', n * 3, off).reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]
        f = np.frombuffer(data, '<u4', m * 3, off + n * 12).reshape(-1, 3)
        off += (n * 12 + m * 15 + 3) & ~3
        tri = v[f]
        lo, hi = tri.min(axis=1), tri.max(axis=1)
        keep = ((hi[:, 0] >= x0) & (lo[:, 0] <= x1) & (hi[:, 1] >= y0) &
                (lo[:, 1] <= y1) & (hi[:, 2] - lo[:, 2] > .5))
        for face in tri[keep]:
            xy = np.unique(face[:, :2], axis=0)
            if len(xy) != 2:
                continue
            p = sh.LineString(xy).intersection(line)
            if p.geom_type != 'Point' or p.is_empty:
                continue
            key = line.project(p)
            hits.setdefault(key, []).append(dict(bloque=label, triangulo=face.tolist()))
    assert off == len(data)
    return [dict(m=s, xy=list(line.interpolate(s).coords[0]), caras=hits[s]) for s in sorted(hits)]


CHECK = r"""
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {Streets} from './explora/src/rutas.js'
import {walk} from './app/proyecto/src/ciudad.js'
const {points,route,extended}=JSON.parse(readFileSync(0,'utf8'))
let street,raw
globalThis.window={pack(id,meta,s){
  assert.equal(id,'base')
  const b=gunzipSync(Buffer.from(s,'base64'))
  let k=0
  const inputs=meta.map(([,n])=>{
    const p=b.byteOffset+k
    k+=(n+3)&~3
    return b.buffer.slice(p,p+n)
  })
  raw=new Uint8Array(inputs[0]).slice()
  street=new Streets(inputs)
}}
await import('./explora/datos/negocios.js')
await import('./explora/datos/base.js')
function run(path){
  const p={x:path[0][0],y:path[0][1]}
  assert(street.free(p.x,p.y))
  let pasos=0,metros=0,salto=0,z=street.height(p.x,p.y)
  for(const [x,y] of path.slice(1)){
    while(Math.hypot(x-p.x,y-p.y)>1e-8){
      const step=Math.min(.05,Math.hypot(x-p.x,y-p.y))
      const d=walk(street,p,Math.atan2(x-p.x,p.y-y),1,0,step)
      assert(d>=step-1e-10 && street.free(p.x,p.y))
      pasos++
      metros+=d
      const next=street.height(p.x,p.y)
      assert(Number.isFinite(next))
      salto=Math.max(salto,Math.abs(z-next))
      z=next
    }
  }
  return {pasos,metros,salto}
}
const states=points.map(([x,y])=>[!!raw[(1000+Math.round(y*4))*3601+2400+Math.round(x*4)],street.free(x,y)])
const both=line=>({ida:run(line),vuelta:run(line.toReversed())})
console.log(JSON.stringify({states,cruces:both(route),exterior:both(extended)}))
"""


def main():
    tramos = {t['id']: t for t in read(OUT / 'tramos-b01.json')}
    ids = sorted(k for k, t in tramos.items() if t['osm'] == WAY)
    assert len(ids) == 3 and all(tramos[k]['acceso'] == 'restringido' for k in ids)
    segments = [sh.LineString(tramos[k]['xy']) for k in ids]
    line = sh.line_merge(sh.MultiLineString(segments), directed=True)
    data = ET.parse(ROOT / 'app/proyecto/geodatos/centro.osm')
    way = data.find(f"way[@id='{WAY}']")
    tags = lambda e: {t.get('k'): t.get('v') for t in e.findall('tag')}
    assert tags(way)['access'] == 'customers'
    nodes = [data.find(f"node[@id='{n.get('ref')}']") for n in way.findall('nd')]
    axis = local(sh.LineString([(float(n.get('lon')), float(n.get('lat'))) for n in nodes]))
    assert np.allclose(axis.coords, line.coords, atol=.000002, rtol=0)
    entrances = [dict(nodo=n.get('id'), xy=xy, fecha=n.get('timestamp'), datos=tags(n))
                 for n, xy in zip(nodes, line.coords) if 'entrance' in tags(n)]
    assert [r['xy'] for r in entrances] == [segments[1].coords[0], segments[1].coords[-1]]
    buildings = {f['properties']['ref']: local(sh.geometry.shape(f['geometry']))
                 for f in read('atlas/datos/edificios.geojson')['features'] if f['properties']['zona'] == 'B01'}
    overlapping = {k: g for k, g in buildings.items() if g.intersects(line)}
    candidates = {r['ref'] for r in rows('atlas/datos/direcciones.csv')
                  if r['zona'] == 'B01' and r['via'] == 'RB PRINCIPAL' and r['numero'] == '55'}
    assert len(buildings) == 953 and len(candidates) == 1 and set(overlapping) == candidates
    footprint = sh.union_all(list(overlapping.values()))
    bodies = {}
    for f in read('atlas/datos/cuerpos.geojson')['features']:
        p = f['properties']
        if p['ref'] in overlapping:
            g = local(sh.geometry.shape(f['geometry']))
            if line.intersects(g):
                bodies[p['id']] = dict(m=line.intersection(g).length, plantas=p['plantas'])
    row, = [r for r in rows(OUT / 'rodeos-cadenas-b01.csv') if r['Tramos'] == ','.join(ids)]
    alternatives = {t['id']: t['xy'] for t in read(OUT / 'alternativas-b01.json') if t['tipo'] == 'Desvío'}
    route = [line.coords[0]]
    for key in row['Ruta'].split(','):
        assert tramos[key]['acceso'] != 'restringido'
        xy = list(map(tuple, alternatives.get(key, tramos[key]['xy'])))
        if xy[0] != route[-1]:
            xy.reverse()
        assert xy[0] == route[-1]
        route.extend(xy[1:])
    path = sh.LineString(route)
    assert route[-1] == line.coords[-1] and path.disjoint(footprint)
    zone = sh.Polygon((np.asarray(atlas['zones']['B01']['rings'][0])-atlas['origin']) @ atlas['inv'])
    approach, = [t['xy'] for t in read(OUT / 'alternativas-b01.json')
                 if t['id'] == ids[-1] and t['tipo'] == 'Aproximación']
    assert tuple(approach[-1]) == route[-1]
    extended = [line.interpolate(1.65).coords[0], *route, *approach[-2::-1]]
    outside = sh.LineString(extended)
    assert zone.covers(outside) and outside.disjoint(footprint)
    assert all(outside.disjoint(g) for g in buildings.values())
    ways = {w['id']: w for w in read('global/fuentes/ejes.json')['elements']
            if w['id'] in (699239567, 680786862)}
    for key, branch in [(699239567, extended[:2]), (680786862, approach)]:
        assert ways[key]['tags']['highway'] == 'pedestrian' and ways[key]['tags']['area'] == 'yes'
        area = local(sh.Polygon([(q['lon'], q['lat']) for q in ways[key]['geometry']]))
        assert area.covers(sh.LineString(branch))
    events = meet_grid(line)
    intervals = list(zip(events, events[1:]))
    mid = [line.interpolate((a + b) / 2).coords[0] for a, b in intervals]
    check = json.loads(subprocess.check_output(
        ['node', '--input-type=module', '-e', CHECK], cwd=ROOT,
        input=json.dumps(dict(points=mid, route=route, extended=extended)).encode()))
    for direction in ['ida', 'vuelta']:
        assert abs(check['cruces'][direction]['metros'] - path.length) < 1e-6
        assert abs(check['exterior'][direction]['metros'] - outside.length) < 1e-6
    states = check.pop('states')
    spans = []
    for (a, b), state in zip(intervals, states, strict=True):
        if spans and spans[-1]['libre'] == state:
            spans[-1]['fin'] = b
        else:
            spans.append(dict(inicio=a, fin=b, libre=state))
    for span in spans:
        g = substring(line, span['inicio'], span['fin'])
        span.update(m=g.length, xy=[g.coords[0], g.coords[-1]], huella=g.intersection(footprint).length)
    sections = []
    for key, s in zip(ids, segments):
        a, b = [line.project(sh.Point(s.coords[i])) for i in [0, -1]]
        covered = sum(max(0, min(b, x['fin']) - max(a, x['inicio'])) for x in spans if not x['libre'][1])
        sections.append(dict(id=key, m=s.length, ocupados=covered, huella=s.intersection(footprint).length))
    walls = mesh_walls(line)
    assert len(walls) == 4 and [len(s['caras']) for s in walls] == [2, 4, 4, 2]
    assert all(raw == final for raw, final in states)
    assert [s['libre'][1] for s in spans] == [True, False, True, False, True]
    assert np.isclose(sections[1]['m'], sections[1]['ocupados'])
    # El generador de Explora reserva cinco celdas por lado para cada árbol.
    trees = []
    for x, y in read('explora/datos/arbolado.json'):
        u, v = np.rint((np.array([x, y]) + [600, 250]) * 4) / 4 - [600, 250]
        cut = line.intersection(sh.box(u-.625, v-.625, u+.625, v+.625))
        if cut.length:
            trees.append(dict(xy=[x, y], m=cut.length, corte=list(cut.coords)))
    assert len(trees) == 1 and np.allclose(trees[0]['corte'], spans[-2]['xy'], atol=1e-6, rtol=0)
    distances = [sh.Point(q).distance(sh.Point(n['xy'])) for q, n in zip([extended[0], extended[-1]], entrances)]
    result = dict(via=WAY, etiquetas=tags(way), fecha=way.get('timestamp'), bocas=entrances,
                  portales=[r for r in rows('atlas/datos/direcciones.csv') if r['ref'] in overlapping],
                  huellas={k: line.intersection(g).length for k, g in overlapping.items()},
                  cuerpos=bodies, longitud=line.length, tramos=sections,
                  orden_libre=['base', 'Streets'], intervalos=spans, paredes=walls, arboles=trees,
                  rodeo=dict(**check, tramos=row['Ruta'], xy=extended,
                             separacion_bocas=distances, distancia_huella=path.distance(footprint),
                             distancia_huella_exterior=outside.distance(footprint)))
    (OUT / 'diana-b01.json').write_text(json.dumps(result, indent=2, ensure_ascii=False), 'utf8')
    print('Ocupación por tramo (m):', [round(r['ocupados'], 3) for r in sections])
    print('Intersección con huellas (m):', result['huellas'], 'Cruces con paredes:', len(walls))
    print('Rodeos:', check)


if __name__ == '__main__':
    atlas = read('atlas/datos/atlas.json')
    project = Transformer.from_crs(4326, 25831, always_xy=True).transform
    main()
