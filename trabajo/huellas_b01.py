"""Contraste geométrico de Centrevila con extractos locales de OpenStreetMap."""
from pathlib import Path
import csv
import json
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app/proyecto/geodatos/lib'))
import numpy as np
from pyproj import Transformer
import shapely as sh
from shapely.geometry import shape
from shapely.ops import nearest_points, substring

OUT = ROOT / 'explora/pruebas'
atlas = json.loads((ROOT / 'atlas/datos/atlas.json').read_text('utf-8-sig'))
project = Transformer.from_crs(4326, 25831, always_xy=True).transform


def to_local(geom):
    utm = sh.transform(geom, project, interleaved=False)
    return sh.transform(utm, lambda points: (points - atlas['origin']) @ atlas['inv'])


def table(name):
    with (ROOT / name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f, delimiter=';'))


def ways(path, ids):
    source = ET.parse(path)
    nodes = {n.get('id'): (float(n.get('lon')), float(n.get('lat'))) for n in source.findall('node')}
    result = {}
    for way in source.findall('way'):
        key = way.get('id')
        if key in ids:
            coords = [nodes[n.get('ref')] for n in way.findall('nd')]
            tags = {t.get('k'): t.get('v') for t in way.findall('tag')}
            result[key] = (way.get('timestamp'), coords, tags)
    return result


def wall():
    date, coords, tags = ways(OUT / 'muro-801981620.osm', {'801981620'})['801981620']
    assert tags['barrier'] == 'wall'
    line = to_local(sh.LineString(coords))
    axes = [(name, sh.LineString(points)) for name, points in
            json.loads((ROOT / 'explora/datos/ejes.json').read_text('utf-8-sig')) if name and len(points)>1]
    result = []
    for end in (52, line.length):
        part = substring(line, 0, end)
        name, axis = min(axes, key=lambda a: a[1].distance(part))
        p, q = nearest_points(part, axis)
        result.append(dict(fecha=date, longitud=end, calle=name, muro=p.coords[0],
                           eje=q.coords[0], separacion=p.distance(q)))
    roads = json.loads((ROOT / 'global/datos/red.geojson').read_text('utf8'))['features']
    road, = [f for f in roads if f['properties']['osm']==151043673]
    detailed = to_local(shape(road['geometry']))
    result[1]['separacion_red'] = line.distance(detailed)
    result[1]['punto_red'] = [p.coords[0] for p in nearest_points(line, detailed)]
    assert result[0]['separacion'] > .69 > result[1]['separacion']
    assert abs(result[1]['separacion_red'] - result[1]['separacion']) < .005
    print(result)
    (OUT / 'separacion-muro-b01.json').write_text(json.dumps(result, indent=2), encoding='utf8')


if __name__ == '__main__':
    wall()
