"""Contraste visual local de Hospital. No publica los mapas ni las ortofotos."""
from tramos_b01 import np, read, root, sh, shape
from huellas_b01 import ways, to_local
from shapely.ops import substring
import json

out = root / 'explora/pruebas'
atlas = read('atlas/datos/atlas.json')
_, coords, tags = ways(out/'muro-801981620.osm', {'801981620'})['801981620']
assert tags['barrier'] == 'wall'
wall = to_local(sh.LineString(coords))
cut = substring(wall, 0, 52)
tail = substring(wall, 52, wall.length)
def select(path, field, key):
    record, = [f for f in read(path)['features'] if f['properties'][field] == key]
    return to_local(shape(record['geometry']))

axis = select('global/datos/red.geojson','osm',151043673)
building = select('atlas/datos/edificios.geojson','ref','3151601CF9635S')
assert building.is_valid
a = sh.shortest_line(tail, axis)
b = sh.shortest_line(tail, building)
assert abs(a.length-.492)<.001 and b.length>0
def utm(line):
    return np.array(line.coords) @ np.linalg.inv(atlas['inv']) + atlas['origin']
print('Corte',utm(cut)[-1])
for name,line in [('Hospital',a),('Edificio',b)]:
    print(name,wall.project(sh.Point(line.coords[0])),line.length,utm(line))
data = {name:utm(line).round(4).tolist() for name,line in
        [('muro',cut),('cola',tail),('calle',axis),('huella',building.exterior),('A',a),('B',b)]}
assert all((out/('hospital-'+k+'.png')).exists() for k in ['2020','2025','lineas'])
html = (root/'trabajo/visor_hospital_b01.html').read_text('utf8')
(out/'Hospital-B01.html').write_text(html.replace('/*GEOMETRIA*/null',json.dumps(data)),encoding='utf8')
