"""Contrasta el grupo elevado de A-18 antes y después del recorte catastral."""
import csv
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from PIL import Image
from tramos_b01 import root, np, sh, shape, project, read

key = '3349806CF9634N_part1'
with ZipFile(root/'app/proyecto/geodatos/BU08308.zip') as archive:
    name, = [n for n in archive.namelist() if n.endswith('buildingpart.gml')]
    with archive.open(name) as src:
        nearby = {}
        box = sh.box(393226,4564720,393256,4564752)
        for _,e in ET.iterparse(src):
            if not e.tag.endswith('}BuildingPart'):
                continue
            for patch in e.findall('.//{*}PolygonPatch'):
                rings = [np.fromstring(r.text,sep=' ').reshape(-1,2) for r in patch.findall('.//{*}posList')]
                p = sh.Polygon(rings[0],rings[1:])
                if p.intersects(box):
                    nearby.setdefault(e.findtext('.//{*}localId'),[]).append(p)
            e.clear()
g, = nearby[key]
f, = [f for f in read('atlas/datos/cuerpos.geojson')['features'] if f['properties']['id']==key]
assert g.hausdorff_distance(sh.transform(shape(f['geometry']),project,interleaved=False)) < .001
with (root/'global/datos/mds.csv').open(encoding='utf-8-sig') as file:
    row, = [r for r in csv.DictReader(file,delimiter=';') if r['hoja']=='mds21']
with (root/'global/datos/alturas.csv').open(encoding='utf-8-sig') as file:
    record, = [r for r in csv.DictReader(file,delimiter=';') if r['cuerpo']==key]
with Image.open(root/'global/fuentes/mds21.tif') as im:
    assert im.tag_v2[33922][3:5] == (392000,4565900) and im.tag_v2[33550][:2] == (1,1)
    z = np.asarray(im)[:,:,0]*float(row['escala'])+float(row['offset'])-14.1
x,y = np.meshgrid(np.arange(393226,393256)+.5,np.arange(4564720,4564752)+.5)
high = z[(4565900-y).astype(int),(x-392000).astype(int)] >= float(record['cubierta_Z'])+4
inside = sh.contains_xy(g,x,y)
assert inside.sum()==155
def connected(mask):
    result = np.zeros_like(mask)
    result[16,15] = True
    assert mask[16,15]
    while True:
        assert not (result[[0,-1],:].any() or result[:,[0,-1]].any())
        extended = result.copy()
        for axis in (0,1):
            for d in (-1,1):
                extended |= np.roll(result,d,axis=axis) & mask
        if np.array_equal(extended,result):
            return result
        result = extended

small = connected(high & inside)
full = connected(high)
assert small.sum()==12
occupied = np.zeros_like(high)
for name,polys in nearby.items():
    for poly in polys:
        occupied |= sh.contains_xy(poly,x,y)
assert (full.sum(), (full&inside).sum(), (full&~occupied).sum()) == (60,17,43)
assert (sh.distance(sh.points(x[small],y[small]),g.boundary)>=1).sum()==1
print('Dentro, otros cuerpos, sin cuerpo, total', (full&inside).sum(),
      (full&occupied&~inside).sum(), (full&~occupied).sum(), full.sum())
print('Centros dentro al ampliar', (full&inside).sum(), 'interiores a 1 m',
      (sh.distance(sh.points(x[small],y[small]),g.boundary)>=1).sum())
print('Extremos E y N',x[full].min(),x[full].max(),y[full].min(),y[full].max())
