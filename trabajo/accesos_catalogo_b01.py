"""Preparar paradas exteriores y verificar las líneas de marcha del catálogo B01."""
import csv
import json
import sys

from tramos_b01 import metric, np, read, root, sh, shape


CASES = (
    ('A-31', '3147801CF9634N', 'Rambla Principal', (-178.166, 131.111), 'dirección municipal'),
    ('A-62', '3345331CF9634N', 'Carrer de Sant Sebastià', (45.530, -41.758), 'posición del inmueble'),
    ('A-64', '3248511CF9634N', 'Carrer de Sant Joan', (-25.993, 166.588), 'posición del inmueble'),
    ('A-66', '3248817CF9634N', 'Carrer de Sant Gregori', (-102.449, 217.307), 'dirección municipal'),
    ('A-76', '3347810CF9634N', 'Carrer dels Caputxins', (-10.200, 113.197), 'dirección municipal'),
)
OFFSET = 1.5
MARGIN = 1


def rows(path):
    with (root / path).open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source, delimiter=';'))


def geometry():
    atlas = read('atlas/datos/atlas.json')
    buildings = {}
    for feature in read('atlas/datos/edificios.geojson')['features']:
        properties = feature['properties']
        if properties['zona'] == 'B01':
            buildings[properties['ref']] = sh.transform(metric(shape(feature['geometry'])),
                                                        lambda p: (p - atlas['origin']) @ atlas['inv'])
    return buildings


def candidates():
    buildings = geometry()
    footprints = sh.STRtree(list(buildings.values()))
    old_results = read('explora/pruebas/accesos-revisado-b01.json')
    assert len({r['ref'] for r in old_results}) == 49
    assert {r['ref'] for r in old_results}.isdisjoint(case[1] for case in CASES)
    tramos = read('explora/pruebas/tramos-b01.json')
    names = {r['ID']: r['Nombre'] for r in rows('explora/pruebas/detalle-tramos-b01.csv')}
    results = []
    for ficha, ref, via, location, kind in CASES:
        footprint = buildings[ref]
        reference = sh.Point(location)
        facade, _ = sh.shortest_line(footprint.boundary, reference).coords
        vector = np.array(facade) - location
        if not footprint.covers(reference):
            vector = -vector
        direction = vector / np.linalg.norm(vector)
        axes = [sh.LineString(t['xy']) for t in tramos if names[t['id']] == via and t['acceso'] != 'restringido']
        nearest = min(axes, key=lambda a: a.distance(sh.Point(facade)))
        _, street = sh.shortest_line(sh.Point(facade), nearest).coords
        assert np.dot(direction, np.array(street) - facade) > 0, (ficha, facade, street)
        stop = sh.Point(facade + direction * OFFSET)
        assert not len(footprints.query(stop, predicate='intersects')), ficha
        results.append(dict(ref=ficha, finca=ref, via=via, referencia=location, tipo=kind,
                            frente=facade, separacionReferencia=sh.Point(facade).distance(reference),
                            parada=list(stop.coords[0])))
    return results


def verify(paths):
    atlas = read('atlas/datos/atlas.json')
    ring, = atlas['zones']['B01']['rings']
    boundary = sh.Polygon((np.array(ring) - atlas['origin']) @ atlas['inv'])
    restricted = [sh.LineString(t['xy']) for t in read('explora/pruebas/tramos-b01.json')
                  if t['acceso'] == 'restringido']
    barriers = [sh.Point(float(n['X']), float(n['Y']))
                for n in rows('explora/pruebas/nodos-b01.csv') if n['Barrera']]
    assert len(restricted) == 34 and len(barriers) == 2
    checks = {}
    for r in paths:
        ref = r['ref']
        line = sh.LineString(r['xy'])
        assert boundary.covers(line), (ref, line.difference(boundary))
        assert r['xy'][0] == [-3, 9] and r['xy'][-1] == r['parada'], ref
        assert all(abs(line.length - r[s]['metros']) < 1e-6 for s in ('ida', 'vuelta')), ref
        restriction = min(line.distance(g) for g in restricted)
        barrier = min(line.distance(g) for g in barriers)
        assert min(restriction, barrier) >= MARGIN, (ref, restriction, barrier)
        checks[ref] = dict(margenPerimetro=line.distance(boundary.boundary),
                           margenRestricciones=restriction, margenBolardos=barrier)
    return checks


if __name__ == '__main__':
    command, = sys.argv[1:]
    assert command in ('puntos', 'verificar')
    print(json.dumps(candidates() if command == 'puntos' else verify(json.load(sys.stdin))))
