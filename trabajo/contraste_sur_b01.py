"""Contrasta T2008 con las huellas de B01 y deja la comparación visual en local."""
from tramos_b01 import metric, np, read, root, sh, shape
from shapely.ops import substring
import json

atlas = read('atlas/datos/atlas.json')
def local(geom):
    return sh.transform(metric(shape(geom)), lambda p: (p-atlas['origin']) @ atlas['inv'])

def pixels(line):
    utm = np.array(line.coords) @ np.linalg.inv(atlas['inv']) + atlas['origin']
    return ((utm-[393140,4564205])*[8,-8]).round(3).tolist()

buildings = {f['properties']['ref']:local(f['geometry'])
             for f in read('atlas/datos/edificios.geojson')['features']
             if f['properties']['zona']=='B01'}
assert len(buildings)==953
old = {r['id']:sh.LineString(r['xy']) for r in read('explora/pruebas/pavimento-b01.json')}
guide = {r['lot']:sh.LineString(r['xy']) for r in read('explora/pruebas/chrome-b01/interior.json')['routes']}
assert len(old)==13 and set(old)==set(guide)
def overlaps(routes):
    return [(key,ref,line.intersection(g).length) for key,line in routes.items()
            for ref,g in buildings.items() if line.intersects(g)]

key='B01-T2008'
ref='3244610CF9634S'
touches=overlaps(old)
print('Contactos anteriores', touches)
assert not overlaps(guide)
assert len(touches)==1 and touches[0][:2]==(key,ref)
first=old[key]
for piece in sh.get_parts(first.intersection(buildings[ref])):
    print('Intervalo',*[round(first.project(sh.Point(piece.coords[i])),4) for i in [0,-1]])
new=sh.LineString(read('explora/pruebas/sur-b01.json')['xy'])
assert all(first.coords[i]==new.coords[i] for i in [0,-1])
assert not overlaps({**old,key:new})
boundary=sh.Polygon(read('explora/datos/perimetro-b01.json'))
assert boundary.covers(new)
print('Separación a la finca',new.distance(buildings[ref]),'mínimo B01',min(new.distance(g) for g in buildings.values()))
print('Perímetro',new.distance(boundary.boundary))
data = dict(anterior=pixels(substring(first,408,first.length)),
            nueva=pixels(substring(new,408,new.length)),
            finca=pixels(buildings[ref].exterior))
page = (root/'trabajo/visor_sur_b01.html').read_text('utf8')
(root/'explora/pruebas/Sur-B01.html').write_text(page.replace('/*DATOS*/null',json.dumps(data)),encoding='utf8')
