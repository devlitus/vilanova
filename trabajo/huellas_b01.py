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


def bodies():
    cases = {r['Identificador'] for r in table('explora/Pendientes-B01.csv') if r['Tipo']=='Cuerpo'}
    audit = {r['Cuerpo']: r for r in table('fachadas/Auditoria-cuerpos.csv') if r['Cuerpo'] in cases}
    ids = {r['OSM'] for r in audit.values()}
    data = ways(ROOT / 'app/proyecto/geodatos/centro.osm', ids)
    extra = ids - data.keys()
    for key in extra:
        data.update(ways(OUT / f'cuerpo-{key}.osm', {key}))
    assert set(data)==ids
    features = json.loads((ROOT / 'atlas/datos/cuerpos.geojson').read_text('utf-8-sig'))['features']
    output = []
    for f in features:
        key = f['properties']['id']
        if key not in cases:
            continue
        r = audit[key]
        osm = r['OSM']
        date, coords, tags = data[osm]
        assert coords[0]==coords[-1]
        poly = to_local(sh.Polygon(coords)).buffer(0)
        part = to_local(shape(f['geometry']))
        percent = round(part.intersection(poly).area/part.area*100,1)
        level = tags.get('building:levels','')
        output.append([key,osm,date,osm in extra,percent,float(r['% cubierto OSM']),level,
                       r['Niveles OSM'],tags.get('building:min_level',''),tags.get('min_height','')])
    assert len(output)==len(cases)==len(audit)==26
    with (OUT / 'contraste-huellas-b01.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter=';')
        writer.writerow(['Cuerpo','OSM','Edición','Extracto adicional','Solape','Auditoría','Niveles','Niveles auditoría','Planta inicial','Altura bajo cuerpo'])
        writer.writerows(sorted(output))
    print(len(output),len(ids),len(extra),sum(r[3] for r in output),min(r[4] for r in output))
    print('Diferencias o indicios de hueco', [r for r in output if r[4]!=r[5] or r[6]!=r[7] or any(r[8:])])


if __name__ == '__main__':
    wall()
    bodies()
