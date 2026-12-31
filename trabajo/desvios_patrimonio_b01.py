"""Comprobar líneas completas y contactos con restricciones tras el ensayo en Chrome."""
from tramos_b01 import read, sh, np

atlas = read('atlas/datos/atlas.json')
rings = [(np.array(r)-atlas['origin']) @ atlas['inv'] for r in atlas['zones']['B01']['rings']]
assert len(rings) == 1
boundary = sh.Polygon(rings[0])
assert boundary.is_valid
previous = {r['ref']: r for r in read('explora/pruebas/accesos-revisado-b01.json')}
result = read('explora/pruebas/desvios-patrimonio-b01.json')
restricted = sh.MultiLineString([r['xy'] for r in read('explora/pruebas/tramos-b01.json')
                                 if r['acceso'] == 'restringido'])
paths = result['paths']
assert len(paths) == len(previous) == 49
assert set(previous) == {r['ref'] for r in paths}
contacts = []
for r in paths:
    old = previous[r['ref']]
    assert r['xy'][0] == old['origen'] == [-3, 9]
    assert r['xy'][-1] == old['destino']
    line = sh.LineString(r['xy'])
    assert boundary.covers(line), (r['ref'], line.difference(boundary))
    for sense in ('ida', 'vuelta'):
        assert abs(line.length-r[sense]['metros']) < 1e-6
    cross = line.intersection(restricted)
    assert cross.length == 0 and cross.equals(sh.LineString(old['ida']).intersection(restricted))
    if not cross.is_empty:
        contacts.append(cross)
    if r['fichas'][0] in ('A-18', 'A-21', 'A-36', 'A-47', 'A-68', 'A-73'):
        print(r['fichas'], 'margen', line.distance(boundary.boundary),
              'fuera', r['ida']['fuera'], r['vuelta']['fuera'], 'huecos', r['huecos'])
print(len(paths)*2, 'trayectos en B01.', len(contacts), 'fincas con contactos previos en',
      sh.get_num_geometries(sh.union_all(contacts)), 'puntos de ejes restringidos.')
