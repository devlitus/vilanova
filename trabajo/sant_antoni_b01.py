"""Sant Antoni, B01. Lee la geometría distribuida y ensaya solo en memoria."""
import base64
import csv
import gzip
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app/proyecto/geodatos/lib'))
import numpy as np
import shapely as sh
from pyproj import Transformer

REF = '3349309CF9634N'
ID = REF + '_part3'


def read(name):
    return json.loads((ROOT / name).read_text('utf-8-sig'))


def catastro():
    with zipfile.ZipFile(ROOT / 'app/proyecto/geodatos/BU08308.zip') as archive:
        def find(suffix):
            return archive.open(next(k for k in archive.namelist() if k.endswith(suffix)))

        fecha = ET.parse(find('.xml')).findtext('.//{*}dateStamp/{*}Date')
        bodies = {}
        for suffix, node in [('building.gml', 'Building'), ('buildingpart.gml', 'BuildingPart')]:
            with find(suffix) as file:
                for _, e in ET.iterparse(file):
                    if not e.tag.endswith('}' + node):
                        continue
                    key = e.findtext('.//{*}localId')
                    if key == REF or (key and key.startswith(REF + '_part')):
                        patch, = e.findall('.//{*}PolygonPatch')
                        rings = [np.fromstring(r.text, sep=' ').reshape(-1, 2)
                                 for r in patch.findall('.//{*}posList')]
                        bodies[key] = sh.Polygon(rings[0], rings[1:])
                        if key == ID:
                            info = {k: e.findtext('.//{*}' + k) for k in (
                                'beginLifespanVersion', 'horizontalGeometryEstimatedAccuracy',
                                'horizontalGeometryReference', 'numberOfFloorsAboveGround')}
                    e.clear()
    assert len(bodies) == 5 and bodies[REF].covers(bodies[ID])
    assert len(bodies[ID].interiors) == 0
    assert bodies[REF + '_part4'].interiors[0].is_ring
    assert sh.Polygon(bodies[REF + '_part4'].interiors[0]).equals(bodies[REF + '_part1'])
    return bodies[ID], dict(fecha=fecha, campos=info, area=bodies[ID].area,
                            huecos={k: len(v.interiors) for k, v in bodies.items()})


def mesh(q):
    # Formato de paquete.piece. El bloque contiene vértices repetidos de fincas colindantes.
    pack = (ROOT / 'explora/datos/barrio.js').read_text('utf8')
    _, meta, encoded = json.loads('[' + pack.removeprefix('window.pack(').removesuffix(')') + ']')
    data = gzip.decompress(base64.b64decode(encoded))
    off = 0
    hits = []
    for label, n, m, kind in meta:
        assert kind == 1
        v = np.frombuffer(data, '<f4', n * 3, off).reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]
        f = np.frombuffer(data, '<u4', m * 3, off + n * 12).reshape(-1, 3)
        off += (n * 12 + m * 15 + 3) & ~3
        # Cada cuerpo tiene un anillo inferior y la cubierta con los mismos XY.
        close = (np.linalg.norm(v[:, None, :2] - q, axis=2) < .001).any(axis=1)
        for start in np.where(close & ~np.roll(close, 1))[0]:
            block = v[start:start + 8]
            if len(block) != 8 or not close[start:start + 8].all():
                continue
            if not np.array_equal(block[:4, :2], block[4:, :2]):
                continue
            if sh.Polygon(block[:4, :2]).hausdorff_distance(sh.Polygon(q)) > .001:
                continue
            faces = f[((f >= start) & (f < start + 8)).all(axis=1)] - start
            assert len(faces) == 10 and np.ptp(block[4:, 2]) < .001
            for i in range(4):
                j = (i + 1) % 4
                side = faces[np.isin(faces, [i, j, i + 4, j + 4]).all(axis=1)]
                assert len(side) == 2 and len(np.unique(side)) == 4
                diagonal = set(side[0]) & set(side[1])
                assert diagonal in ({i, j + 4}, {j, i + 4})
            hits.append(dict(bloque=label, vertices=block.tolist(), caras=faces.tolist()))
    assert off == len(data) and len(hits) == 1
    return hits[0]


WALK = r"""
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {Streets} from './explora/src/rutas.js'
import {walk,distance} from './app/proyecto/src/ciudad.js'
const {xy,cells}=JSON.parse(readFileSync(0,'utf8'))
let data
globalThis.window={pack(id,meta,s){
  assert.equal(id,'base')
  const b=gunzipSync(Buffer.from(s,'base64'))
  let k=0
  data=meta.map(([,n])=>{
    const p=b.byteOffset+k
    k+=(n+3)&~3
    return b.buffer.slice(p,p+n)
  })
}}
await import('./explora/datos/negocios.js')
await import('./explora/datos/base.js')
const index=(x,y)=>(1000+Math.round(y*4))*3601+2400+Math.round(x*4)
const pos=([x,y])=>({x,y})
function run(street,path){
  const p=pos(path[0])
  assert(street.free(p.x,p.y))
  let pasos=0,metros=0,salto=0,z=street.height(p.x,p.y)
  for(const q of path.slice(1).map(pos)){
    while(distance(p,q)>1e-8){
      const step=Math.min(.05,distance(p,q))
      const d=walk(street,p,Math.atan2(q.x-p.x,p.y-q.y),1,0,step)
      if(d<step-1e-9)return {bloqueo:p,pasos}
      assert(street.free(p.x,p.y) && street.pav[index(p.x,p.y)])
      const next=street.height(p.x,p.y)
      salto=Math.max(salto,Math.abs(z-next))
      z=next
      pasos++
      metros+=d
    }
  }
  return {pasos,metros,salto,error:distance(p,pos(path.at(-1)))}
}
const original=new Streets(data)
const control=[run(original,xy),run(original,xy.toReversed())]
assert(control.every(t=>t.bloqueo))
const grid=new Uint8Array(data[0].slice(0))
let edits=0
for(const [x,y] of cells){
  const i=index(x,y)
  assert(original.pav[i])
  if(!grid[i]){grid[i]=1;edits++}
}
const test=new Streets([grid.buffer,...data.slice(1)])
const paso=[run(test,xy),run(test,xy.toReversed())]
assert(paso.every(t=>t.error<1e-8 && Number.isFinite(t.salto)))
const laterales=[318,323].map(y=>run(test,[[25,320],[25,y]]))
assert(laterales.every(t=>t.bloqueo && t.pasos>0))
console.log(JSON.stringify({control,edits,paso,laterales}))
"""


def main():
    footprint, info = catastro()
    atlas = read('atlas/datos/atlas.json')
    def local(q):
        return (np.asarray(q) - atlas['origin']) @ atlas['inv']
    tr = Transformer.from_crs(4326, 25831, always_xy=True).transform
    f = next(f for f in read('atlas/datos/cuerpos.geojson')['features'] if f['properties']['id'] == ID)
    utm = sh.transform(sh.geometry.shape(f['geometry']), tr, interleaved=False)
    info['desvioAtlas_m'] = footprint.hausdorff_distance(utm)
    assert info['desvioAtlas_m'] < .001
    q = local(footprint.exterior.coords)[:-1]
    model = mesh(q)
    with (ROOT / 'global/datos/alturas.csv').open(encoding='utf-8-sig') as file:
        model['altura'] = next(r for r in csv.DictReader(file, delimiter=';') if r['cuerpo'] == ID)
    assert model['altura']['lote'] == 'B01-T2011'
    model['frentes'] = [r for r in read('explora/datos/frentes.json') if r['ref'] == REF
                        and sh.Polygon(q).boundary.distance(sh.Point(r['x'], r['y'])) < .03]
    assert len(model['frentes']) == 2 and all(r['kind'] == 5 for r in model['frentes'])
    osm = read('global/fuentes/ejes.json')
    way = next(e for e in osm['elements'] if e['type'] == 'way' and e['id'] == 802728494)
    assert way['tags']['tunnel'] == 'building_passage'
    red = next(f['properties'] for f in read('global/datos/red.geojson')['features']
               if f['properties']['osm'] == way['id'])
    assert red['fuente'] == 'tipo'
    tramos = {t['id']: t['xy'] for t in read('explora/pruebas/tramos-b01.json')}
    a, b, c = (tramos['B01-T2011-' + k] for k in ('151043682-02', '802728494-01', '802728495-01'))
    assert a[-1] == b[0] and b[-1] == c[0]
    raw = local([tr(p['lon'], p['lat']) for p in way['geometry']])
    assert np.max(np.abs(raw - b)) < .001
    xy = a + b[1:] + c[1:]
    axis = sh.LineString(xy)
    section = axis.intersection(sh.Polygon(q))
    assert section.geom_type == 'LineString'
    # Tres filas de centros libres, margen transversal de ensayo ±25 cm.
    # Se abre solo la franja entre las dos bocas, con 50 cm para el borde rasterizado.
    x0, _, x1, _ = section.bounds
    cells = [[i / 4, j / 4] for i in range(int(np.ceil(4*x0))-2, int(np.floor(4*x1))+3)
             for j in range(1279, 1282)]
    barrio = sh.Polygon(local(atlas['zones']['B01']['rings'][0]))
    assert barrio.covers(axis) and barrio.covers(sh.MultiPoint(cells))
    result = subprocess.run(['node', '--input-type=module', '-e', WALK], cwd=ROOT, check=True,
                            input=json.dumps(dict(xy=xy, cells=cells)), text=True, stdout=subprocess.PIPE)
    test = json.loads(result.stdout)
    assert test['edits'] == 52 and all(abs(t['metros'] - axis.length) < 1e-6 for t in test['paso'])
    assert all(abs(t['bloqueo']['x'] - x) < .1 for t, x in zip(test['control'], [23.347, 27.889]))
    report = dict(catastro=info, modelo=model, fechaOSM=osm['osm3s']['timestamp_osm_base'],
                  tags=way['tags'], red=red, eje=xy, cruce=list(section.coords), longitud=section.length,
                  ensayo=test, celdasPropuestas=cells)
    (ROOT / 'explora/pruebas/sant-antoni-b01.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print(info, report['cruce'], report['longitud'], report['ensayo'])


if __name__ == '__main__':
    main()
