"""Comprobar el perímetro y separar cruces de ejes restringidos de aproximaciones libres."""
from tramos_b01 import read, sh, np

atlas = read('atlas/datos/atlas.json')
rings = [(np.array(r)-atlas['origin']) @ atlas['inv'] for r in atlas['zones']['B01']['rings']]
assert len(rings) == 1
boundary = sh.Polygon(rings[0])
assert boundary.is_valid
tramos = read('explora/pruebas/tramos-b01.json')
restricted = {r['id']: sh.LineString(r['xy']) for r in tramos if r['acceso'] == 'restringido'}
assert len(restricted) == 34
rows = read('explora/pruebas/enlaces-circuitos-b01.json')['results']
assert [r['ref'] for r in rows] == [f'C{i:02}' for i in range(2, 16)]
assert sum(r['tramos'] for r in rows) == 38
diagnostic_axes = {'C10': '05', 'C11': '05', 'C12': '04'}
for r in rows:
    line = sh.LineString(r['xy'])
    assert boundary.covers(line), (r['ref'], line.difference(boundary))
    for sense in ('ida', 'vuelta'):
        assert abs(line.length-r[sense]['metros']) < 1e-6
    crosses = {k: line.intersection(v) for k, v in restricted.items() if line.intersects(v)}
    distance, nearest = min((line.distance(v), k) for k, v in restricted.items())
    if r['mode'].startswith('diagnóstico'):
        axis = f"B01-T1911-98110933-{diagnostic_axes[r['ref']]}"
        assert list(crosses) == [axis] and crosses[axis].geom_type == 'Point', r['ref']
        search = r['busqueda']
        assert search['pares'] == search['origenes'] * search['destinos'], r['ref']
    else:
        minimum = .1 if r['mode'] == 'exclusión 0,20 m' else 1.9
        assert not crosses and distance > minimum, r['ref']
    gaps = r['huecosViarios']
    for gap in gaps:
        assert 0 <= gap['inicio'] < gap['fin'] <= line.length + 1e-6
        assert abs(gap['fin'] - gap['inicio'] - gap['metros']) < 1e-8
    if r['ref'] in ('C03', 'C13'):
        before = r['busqueda']['huecosIniciales']
        assert max((gap['metros'] for gap in gaps), default=0) < max(gap['metros'] for gap in before)
    print(r['ref'], 'margen', line.distance(boundary.boundary),
          'distancia a restricción', distance, nearest, 'contactos',
          {k: v.wkt for k, v in crosses.items()})
for label, selected in [('libres', [r for r in rows if not r['mode'].startswith('diagnóstico')]),
                        ('total', rows)]:
    tests = [r[s] for r in selected for s in ('ida', 'vuelta')]
    print(label, len(tests), {k: sum(t[k] for t in tests) for k in ('metros', 'pasos', 'choques', 'fuera')},
          'salto', max(t['salto'] for t in tests))
