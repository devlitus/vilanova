"""Inventario de geometrías de B01 para orientar la verificación del paseo."""
import csv, json, sys, collections
from pathlib import Path
import xml.etree.ElementTree as ET
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'app/proyecto/geodatos/lib'))
import shapely as sh
from shapely.geometry import shape
from pyproj import Transformer

def read(path):
    return json.loads((root/path).read_text('utf-8-sig'))

project = Transformer.from_crs(4326,25831,always_xy=True).transform
def metric(g):
    return sh.transform(g,project,interleaved=False)

lots = {f['properties']['id']:metric(shape(f['geometry'])) for f in read('atlas/datos/lotes.geojson')['features'] if f['properties']['zona']=='B01'}
roads = {f['properties']['osm']:f for f in read('global/datos/red.geojson')['features']}
tags = {e['id']:e['tags'] for e in read('global/fuentes/ejes.json')['elements'] if e['type']=='way' and 'tags' in e}
doc = ET.parse(root/'app/proyecto/geodatos/centro.osm')
nodes = {n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in doc.findall('node')}
areas = {int(w.get('id')):w for w in doc.findall('way')}
rows = []
with (root/'explora/taller/calles-B01.csv').open(encoding='utf-8-sig') as file:
    features = list(csv.DictReader(file,delimiter=';'))
for feature in features:
    key = int(feature['OSM'])
    area = feature['Tipo']=='área peatonal'
    if area:
        way = areas[key]
        g = metric(sh.Polygon([nodes[n.get('ref')] for n in way.findall('nd')])).buffer(0)
        t = {n.get('k'):n.get('v') for n in way.findall('tag')}
        footprint = g
    else:
        f = roads[key]
        t = tags[key]
        g = metric(shape(f['geometry']))
        width = max(f['properties']['ancho'],5.5 if feature['Tipo']=='pedestrian' else 0)
        footprint = g.buffer(width/2,quad_segs=3)
    for lot,geom in lots.items():
        if not footprint.intersects(geom): continue
        part = g.intersection(geom)
        value = part.area if area else part.length
        rows.append([lot,key,feature['Tipo'],t.get('foot',''),t.get('access',''),('área' if area else 'eje') if value>0 else 'solo borde',round(value,3),'m²' if area else 'm'])
assert len(lots)==13 and set(lots)=={r[0] for r in rows}
assert {int(f['OSM']) for f in features}=={r[1] for r in rows}
with (root/'explora/pruebas/red-lotes-B01.csv').open('w',encoding='utf-8-sig',newline='') as out:
    writer=csv.writer(out,delimiter=';')
    writer.writerow(['Lote','OSM','Tipo','foot','access','Intersección','Medida','Unidad'])
    writer.writerows(sorted(rows))
print(len(features),len(rows),collections.Counter(r[5] for r in rows))
print(collections.Counter((r[3],r[4]) for r in rows))
