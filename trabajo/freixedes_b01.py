"""Contrasta el perfil LiDAR de A-23 con los tres cuerpos del atlas, sin abrir escenas."""
import csv
import json
from urllib.request import urlopen
from PIL import Image
from tramos_b01 import np, out, project, read, root, sh, shape

ref = '3249008CF9634N'
parts = {f['properties']['id']: sh.transform(shape(f['geometry']), project, interleaved=False)
         for f in read('atlas/datos/cuerpos.geojson')['features'] if f['properties']['ref'] == ref}
assert len(parts) == 3
source = read('global/fuentes/mds21.json')['url']
with (root/'global/datos/mds.csv').open(encoding='utf-8-sig') as file:
    row, = [r for r in csv.DictReader(file, delimiter=';') if r['hoja'] == 'mds21']
with Image.open(root/'global/fuentes/mds21.tif') as im:
    assert im.tag_v2[33922][3:5] == (392000, 4565900) and im.tag_v2[33550][:2] == (1, 1)
    j, i = np.mgrid[1140:1170, 1188:1203]
    x, y = 392000.5+i, 4565899.5-j
    z = np.asarray(im)[j,i,0]*float(row['escala'])+float(row['offset'])

masks = [sh.contains_xy(parts[f'{ref}_part{k}'], x,y) for k in (1,2,3)]
inside = np.logical_or.reduce(masks)
high = inside & (z > 42)
assert np.all((inside & (z > 41)) == (inside & (z > 44)))
assert high.sum() == 12
print('Centros altos por cuerpo', [int((m & high).sum()) for m in masks])
print('Rango X e Y', x[high].min(), x[high].max(), y[high].min(), y[high].max())
q = np.percentile(z[masks[2]], [25,50,75])
print('Cuerpo 3', masks[2].sum(), 'cuartiles locales', q-14.1, 'RIC', q[2]-q[0])
assert masks[2].sum() == 33 and q[2]-q[0] >= 3.75

for line in (1145,1149,1150,1151,1152,1153,1159):
    cache = out/f'freixedes-{line}.json'
    if not cache.exists():
        url = (source+'&REQUEST=GetFeatureInfo&QUERY_LAYERS='+source.split('LAYERS=')[1]
               +f'&I=1196&J={line}&INFO_FORMAT=application/json')
        with urlopen(url, timeout=20) as response:
            data = json.load(response)
        cache.write_text(json.dumps(data), encoding='utf8')
    point = json.loads(cache.read_bytes())['features'][0]['properties']
    k = (line-1140, 1196-1188)
    assert (float(point['x']), float(point['y'])) == (x[k], y[k])
    h = float(point['Elevació'])
    assert abs(z[k]-h) < .26
    part, = [n for n,m in enumerate(masks,1) if m[k]]
    print(y[k], part, round(h,3), round(h-14.1,3))
