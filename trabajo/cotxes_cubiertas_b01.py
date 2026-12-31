"""Comprueba los dos perfiles de Cotxes en la malla de edificios ICGC de 1 m."""
import csv
import json
from urllib.request import urlopen
from tramos_b01 import np, out, project, read, root, sh, shape

source = read('global/fuentes/mds21.json')['url']
targets = {6: '3246302CF9634N_part11', 7: '3246301CF9634N_part2'}
with (root/'global/datos/alturas.csv').open(encoding='utf-8-sig') as file:
    rows = {r['cuerpo']: r for r in csv.DictReader(file, delimiter=';') if r['lote']=='B01-T2010'}
parts = {f['properties']['id']: sh.transform(shape(f['geometry']), project, interleaved=False)
         for f in read('atlas/datos/cuerpos.geojson')['features'] if f['properties']['id'] in rows}
assert set(targets.values()) <= parts.keys()
sites = {k: sh.union_all([g for n,g in parts.items() if n.split('_')[0]==v.split('_')[0]])
         for k,v in targets.items()}
assert sites[6].intersection(sites[7]).area < .001

for k,name in targets.items():
    geom = parts[name]
    other = sites[13-k]
    print(k, 'área', round(geom.area,3), 'distancia a la otra finca', round(geom.distance(other),3))
    x0,y0,x1,y1 = map(int,geom.bounds)
    cells = []
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            p = sh.Point(x+.5,y+.5)
            if not geom.contains(p):
                continue
            cache = out/f'cotxes-{x}-{y}.json'
            if not cache.is_file():
                query = (source+'&REQUEST=GetFeatureInfo&QUERY_LAYERS='+source.split('LAYERS=')[1]
                         +f'&I={x-392000}&J={4565899-y}&INFO_FORMAT=application/json')
                with urlopen(query,timeout=20) as res:
                    data = json.load(res)
                cache.write_text(json.dumps(data),encoding='utf8')
            data = json.loads(cache.read_bytes())
            assert data['name'] == source.split('LAYERS=')[1]
            f = data['features'][0]['properties']
            assert (float(f['x']),float(f['y'])) == (p.x,p.y)
            z = float(f['Elevació'])-14.1
            cells.append(z)
            print(p.x,p.y,round(z,3),round(p.distance(other),3))
    r = rows[name]
    assert len(cells)==int(r['muestras'])==10
    assert abs(np.median(cells)-float(r['mediana_MDS_Z'])) < .26
    print('Mediana, diferencia y muestras > 4 m sobre el plano',
          round(np.median(cells),3),round(np.median(cells)-float(r['cubierta_Z']),3),
          sum(z>float(r['cubierta_Z'])+4 for z in cells))
print('Separación entre centroides', round(parts[targets[6]].centroid.distance(parts[targets[7]].centroid),3))
