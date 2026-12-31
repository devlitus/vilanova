"""Contrasta direcciones patrimoniales de B01 con el tipo de posición y las entradas OSM."""
import csv
import json
import math
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app/proyecto/geodatos/lib'))
import numpy as np
from pyproj import Transformer

PROOF = ROOT / 'explora/pruebas'
RADII = (2, 5, 10)


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter=';'))


def number(text):
    return text.upper().replace(' ', '')


def street(text):
    plain = ''.join(c for c in unicodedata.normalize('NFD', text.upper())
                    if not unicodedata.combining(c))
    words = plain.replace("L'", ' ').replace('L’', ' ').split()
    if not words:
        return ''
    kind = {'CARRER': 'CL', 'RAMBLA': 'RB', 'PLACA': 'PZ'}
    return ' '.join([kind.get(words[0], words[0])] +
                    [w for w in words[1:] if w not in ('DE', 'DEL', 'DELS', 'LES', 'LA')])


def positions():
    with ZipFile(ROOT / 'atlas/fuentes/AD08308.zip') as archive:
        root = ET.fromstring(archive.read('A.ES.SDGC.AD.08308.gml'))
    result = {}
    for address in root.iterfind('.//{*}Address'):
        ref = address.attrib['{http://www.opengis.net/gml/3.2}id'].split('.')[-1]
        portal = number(address.findtext('.//{*}LocatorDesignator/{*}designator'))
        pos = address.find('.//{*}GeographicPosition')
        assert pos.find('.//{*}Point').get('srsName').endswith(':25831')
        xy = tuple(map(float, pos.findtext('.//{*}pos').split()))
        result.setdefault((ref, portal, xy), []).append(pos.findtext('{*}specification'))
    return result


def entrances():
    root = ET.parse(ROOT / 'app/proyecto/geodatos/centro.osm').getroot()
    box = root.find('bounds')
    project = Transformer.from_crs(4326, 25831, always_xy=True)
    inverse = Transformer.from_crs(25831, 4326, always_xy=True)
    nodes = []
    for node in root.findall('node'):
        tags = {t.get('k'): t.get('v') for t in node.findall('tag')}
        if tags.get('entrance') not in ('main', 'yes', 'staircase'):
            continue
        point = project.transform(float(node.get('lon')), float(node.get('lat')))
        nodes.append((point, node.get('id'), tags, node.get('timestamp')[:10]))

    def in_bounds(xy):
        lon, lat = inverse.transform(*xy)
        return (float(box.get('minlon')) <= lon <= float(box.get('maxlon')) and
                float(box.get('minlat')) <= lat <= float(box.get('maxlat')))

    return nodes, in_bounds


def main():
    revised = '--revisado' in sys.argv
    suffix = '-revisado' if revised else ''
    positions_by_key = positions()
    nodes, in_bounds = entrances()
    atlas = json.loads((ROOT / 'atlas/datos/atlas.json').read_bytes())
    addresses = rows(ROOT / 'atlas/datos/direcciones.csv')
    results = []
    for row in rows(PROOF / f'accesos{suffix}-b01.csv'):
        if not row['Lote finca'].startswith('B01-'):
            continue
        ref, via, portal = row['Referencia'], row['Vía'], number(row['Portal'])
        addr, = [a for a in addresses if a['ref'] == ref and a['via'] == via
                 and number(a['numero']) == portal and a['zona'] == 'B01']
        xy = float(addr['E']), float(addr['N'])
        spec, = positions_by_key[ref, portal, xy]
        assert spec in ('Entrance', 'Parcel')
        dest = float(row['X']), float(row['Y'])
        candidates = []
        for point, node_id, tags, date in nodes:
            if street(tags.get('addr:street', '')) != street(via):
                continue
            if number(tags.get('addr:housenumber', '')) != portal:
                continue
            dist = math.dist(xy, point)
            if dist > max(RADII):
                continue
            local = (np.array(point) - atlas['origin']) @ atlas['inv']
            candidates.append(dict(id=node_id, entrada=tags['entrance'], fecha=date,
                                   distancia_m=dist, destino_m=math.dist(local, dest)))
        candidates.sort(key=lambda c: c['distancia_m'])
        counts = {r: sum(c['distancia_m'] <= r for c in candidates) for r in RADII}
        results.append(dict(ficha=row['Ficha'], via=via, portal=portal, ref=ref,
                            tipo=spec, en_extracto=in_bounds(xy), conteos=counts,
                            candidatos=candidates))

    assert len(results) == 49 and len({r['ref'] for r in results}) == (49 if revised else 48)
    assert Counter(r['tipo'] for r in results) == {'Entrance': 41, 'Parcel': 8}
    assert sum(not r['en_extracto'] for r in results) == 15
    assert Counter(r['conteos'][5] for r in results if r['tipo'] == 'Entrance') == {
        0: 19 - int(revised), 1: 21 + int(revised), 3: 1}
    assert {(r['ficha'], r['portal']) for r in results
            if all(r['conteos'][radius] == 1 for radius in RADII)} == {
        ('A-19', '3'), ('A-34', '7'), ('A-52', '3'), ('A-78', '41')} | ({('A-74', '1')} if revised else set())
    print(Counter((r['tipo'], r['en_extracto']) for r in results))
    for radius in RADII:
        print(radius, Counter((r['tipo'], r['conteos'][radius]) for r in results))
    for r in results:
        if r['candidatos']:
            print(r['ficha'], r['portal'], r['tipo'], *[
                (c['id'], round(c['distancia_m'], 3), round(c['destino_m'], 3))
                for c in r['candidatos']])
    (PROOF / f'portales{suffix}-b01.json').write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


if __name__ == '__main__':
    main()
