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

samples = {}
for k,name in targets.items():
    samples[k] = []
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
            samples[k].append((p.x,p.y,z))
            print(p.x,p.y,round(z,3),round(p.distance(other),3))
    r = rows[name]
    assert len(cells)==int(r['muestras'])==10
    assert abs(np.median(cells)-float(r['mediana_MDS_Z'])) < .26
    print('Mediana, diferencia y muestras > 4 m sobre el plano',
          round(np.median(cells),3),round(np.median(cells)-float(r['cubierta_Z']),3),
          sum(z>float(r['cubierta_Z'])+4 for z in cells))
print('Separación entre centroides', round(parts[targets[6]].centroid.distance(parts[targets[7]].centroid),3))

# Visor local sin peticiones de red ni recursos de terceros.
def svg_path(geom):
    def ring(coords):
        return "M"+"L".join(f"{(x-393190)*10:.2f},{(4564512-y)*10:.2f}" for x,y in coords)+"Z"
    return "".join(ring(r.coords) for g in sh.get_parts(geom) for r in [g.exterior,*g.interiors])


def fmt(v):
    return f"{v:.3f}".replace(".",",")


page = """<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cotxes 6 y 7 · Centrevila</title>
<style>
*{box-sizing:border-box}body{font:16px/1.5 system-ui;color:#162d38;background:#f3f5f4;max-width:1080px;margin:auto;padding:3vw}
h1,h2,p{margin:0 0 .65rem}h1{font-size:clamp(24px,4vw,36px)}small{font-weight:bold;letter-spacing:.1em;color:#476570}
main{display:grid;grid-template-columns:1fr 1.15fr;gap:16px;margin:18px auto}
section,article{background:white;border:1px solid #d5dfdf;border-radius:14px;padding:16px}
article+article{margin-top:14px}svg{width:100%;display:block}button{font:inherit;border:1px solid #8da3ac;padding:7px 12px;border-radius:20px;cursor:pointer;background:white}
button[aria-pressed=true]{background:#183c4d;color:white}h2{font-size:18px}td{padding:4px;text-align:right;font-variant-numeric:tabular-nums}
table{width:100%;font-size:14px}td:first-child{text-align:left}tr:nth-child(even){background:#eff4f4}
details{margin-top:10px}summary{cursor:pointer}a{color:#155a69}
@media(max-width:720px){main{grid-template-columns:1fr}section,article{padding:12px}button{font-size:14px}}
</style>
<small>CENTREVILA · PATRIMONIO · 31 DIC 2026</small><h1>Las dos torres de Cotxes</h1>
<p>Los puntos representan centros de celdas de 1 m. La posición exacta de cada torre sigue en estudio.</p>
<button aria-pressed="true" data-id="0">Ambas fincas</button>
<button aria-pressed="false" data-id="7">Cotxes 7</button>
<button aria-pressed="false" data-id="6">Cotxes 6</button>
<main><section><svg viewBox="0 0 400 450" role="img" aria-label="Planta de los dos edificios y centros consultados, norte arriba">"""
cards = ""
for k,color,label in [(7,"#00796c","Sales i Vidal"),(6,"#aa4923","Ramona i Maynés")]:
    name = targets[k]
    top = float(rows[name]['cubierta_Z'])
    med = float(np.median([z for x,y,z in samples[k]]))
    page += f'<g id="g{k}" fill="{color}"><path d="{svg_path(sites[k])}" fill-opacity=".09" stroke="{color}" fill-rule="evenodd"/>'
    page += f'<path d="{svg_path(parts[name])}" fill-opacity=".24" stroke="{color}"/>'
    page += f'<text x="{281 if k==7 else 350}" y="{95 if k==7 else 315}" font-size="24" font-weight="bold">{k}</text>'
    table = ""
    for x,y,z in samples[k]:
        page += f'<circle cx="{(x-393190)*10}" cy="{(4564512-y)*10}" r="3.6" stroke="white"><title>{x} · {y} · Z {z:.3f}</title></circle>'
        table += f'<tr><td>{x}</td><td>{y}</td><td>{z:.3f}</td></tr>'.replace(".",",")
    page += '</g>'
    cards += f'<article id="a{k}"><h2 style="color:{color}">{k} · {label}</h2><p>Cuerpo {name.split("part")[1]} · Mediana <b>+{fmt(med-top)} m</b> sobre el plano asignado</p>'
    for title,value,fill in [('Plano asignado',top,'#647886'),('Mediana ICGC',med,color)]:
        cards += f'<div>{title} · {fmt(value)} m</div><div style="width:{value/30*100:.2f}%;height:10px;background:{fill};margin-bottom:8px"></div>'
    cards += f'<details><summary>Ver las diez cotas locales</summary><table><tr><th>X</th><th>Y</th><th>Z (m)</th></tr>{table}</table></details></article>'
page += """<path d="M12 430h50" stroke="#162d38" stroke-width="3"/><text x="12" y="420">5 m</text><text x="347" y="35">N ↑</text></svg>
<p>Las dos zonas más oscuras son las cubiertas estudiadas. Sus centros distan 14,19 m.</p></section><div>"""+cards+"""</div></main>
<p>ICGC · Terreno y edificios 2021–2023. Coordenadas EPSG 25831. Z local respecto a 14,10 m. Las barras comparten una escala de 0 a 30 m.</p>
<a href="../../documentacion/Patrimonio-B01.md">Fuentes y método</a>
<script>
for(const b of document.querySelectorAll('button')) b.onclick=()=>{
 const id=b.dataset.id;
 for(const other of document.querySelectorAll('button'))other.setAttribute('aria-pressed',String(other===b));
 for(const k of ['6','7']){
 const selected=id==='0'||id===k;
 document.getElementById('g'+k).style.opacity=selected?1:.13;
 document.getElementById('a'+k).hidden=!selected;
 }
};
</script></html>"""
(out/'Cotxes67-B01.html').write_text(page,encoding='utf8')
