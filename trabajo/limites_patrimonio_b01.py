"""Comprueba los segmentos completos de las 49 aproximaciones patrimoniales."""
from tramos_b01 import np, sh, read

atlas = read('atlas/datos/atlas.json')
rings = [(np.array(r)-atlas['origin']) @ atlas['inv'] for r in atlas['zones']['B01']['rings']]
assert len(rings)==1
boundary = sh.Polygon(rings[0])
assert boundary.is_valid
original = {r['ref']:r for r in read('explora/pruebas/accesos-b01.json')}
updated = {r['ref']:r for r in read('explora/pruebas/accesos-revisado-b01.json')}
assert len(original)==48 and updated.keys()-original.keys()=={'3348101CF9634N'}
assert updated['3348101CF9634N']['fichas']==['A-74']
for ref,r in updated.items():
    assert r['ida']==r['vuelta'][::-1]
    if ref in original:
        old = original[ref]['ida']
        if ref=='3349806CF9634N':
            assert old[:-2]+old[-1:]==r['ida']
            print('Salida anterior en metros',sh.LineString(old).difference(boundary).length)
        else:
            assert old==r['ida']
    for sense in ('ida','vuelta'):
        line = sh.LineString(r[sense])
        test = r['prueba'][sense]
        assert boundary.covers(line), (ref,sense,line.difference(boundary).length)
        assert not test['choques'] and not test['exterior']
        assert abs(line.length-test['metros'])<1e-6
        if ref=='3349806CF9634N':
            print(sense,line.length,'margen mínimo',line.distance(boundary.boundary))
print(len(updated)*2,'trayectos en B01')
