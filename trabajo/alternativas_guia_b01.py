"""Contraste geométrico del paquete instalado y las alternativas de pavimento."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,'app/proyecto/geodatos/lib')
from shapely.geometry import LineString,Polygon
def read(path):
    return json.loads(Path(path).read_bytes())
game=read('explora/pruebas/chrome-b01/interior.json')
chrome=read('explora/pruebas/chrome-b01/pavimento.json')
assert game['sha256']==chrome['sha256']==hashlib.sha256(Path('explora/juego.js').read_bytes()).hexdigest()
original={r['lot']:LineString(r['xy']) for r in game['routes']}
runs={r['id']:r for r in chrome['runs']}
routes=read('explora/pruebas/pavimento-b01.json')
restricted=[LineString(r['xy']) for r in read('explora/pruebas/tramos-b01.json') if r['acceso']=='restringido']
boundary=Polygon(read('explora/datos/perimetro-b01.json'))
assert len(routes)==len(original)==len(runs)==13 and len(restricted)==34
assert set(original)==set(runs)=={r['id'] for r in routes}
for r in routes:
    key=r['id']
    a,b=original[key],LineString(r['xy'])
    assert boundary.covers(a) and boundary.covers(b)
    assert all(a.coords[i]==b.coords[i] for i in [0,-1])
    gap=min(b.distance(t) for t in restricted)
    assert gap>=1.9 and abs(gap-r['ejeRestringidoMasCercano']['metros'])<1e-6
    for direction in ['a','b']:
        row=runs[key][direction]
        assert row['hits']==0 and abs(row['metres']-b.length)<1e-6
    print(key, 'cruces iniciales',sum(a.intersects(t) for t in restricted),
          'margen alternativo',round(gap,3),'longitud',round(b.length,2))
