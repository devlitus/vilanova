"""Contrasta el aviso de llegada con las bandas de ensayo sin alterar el punto T2008."""
import hashlib
import huecos_viales_b01 as h
from tramos_b01 import read, root, sh

h.ways = {w['id']: w for w in read('global/fuentes/ejes.json')['elements'] if w['type']=='way'}
roads = {f['properties']['osm']: f['properties'] for f in read('global/datos/red.geojson')['features']}
segments = read('explora/pruebas/tramos-b01.json')
foot = h.corridors(segments, roads, 'peatonal').union(h.pedestrian(h.ways[680786862]))
axes = {s['osm']:sh.LineString(s['xy']) for s in segments if s['lote']=='B01-T2008'}
assert h.ways[680994107]['tags']['footway']=='sidewalk'
assert h.ways[98003525]['tags']['highway']=='residential'
assert roads[680994107]['ancho']==2.1
route = read('explora/pruebas/sur-b01.json')
test = read('explora/pruebas/chrome-b01/acera.json')
assert test['sha256']==hashlib.sha256((root/'explora/juego.js').read_bytes()).hexdigest()
assert test['xy']==route['xy'][:len(test['xy'])]
stop = test['xy'][-1]
part = sh.LineString(route['sur'][:route['sur'].index(stop)+1])
assert foot.covers(part) and abs(part.length-93.65)<1e-6
assert all(t['hits']==0 and abs(t['metres']-513.5)<1e-6 for t in test['runs']['pair'])
target = sh.Point(route['xy'][-1])
assert target.distance(foot)>1.73
print('Distancia a la unión peatonal',target.distance(foot))
print('Distancia a los ejes', {k:target.distance(v) for k,v in axes.items()})
print('Margen del tramo sur',part.distance(foot.boundary))
assert [t['dt'] for t in test['trials']]==[.025,.05,.09]
for sample in test['trials']:
    p = sh.Point(sample['x'],sample['y'])
    assert sample['closed'] and sample['notice']=='Has llegado · Carrer de Josep Llanza'
    assert p.distance(part)<1e-7 and p.distance(target)<3
    assert p.distance(axes[680994107])<roads[680994107]['ancho']/2
    assert p.distance(axes[98003525])>roads[98003525]['ancho']/2
    print(sample['dt'],p.distance(target),p.distance(axes[680994107]),p.distance(axes[98003525]))
