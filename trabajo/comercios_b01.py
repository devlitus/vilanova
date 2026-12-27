"""Contraste de locales de B01 con el extracto OSM y el directorio municipal local."""
import csv, json, re, unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
def norm(s):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()))
def portal(s):
    return norm(re.split(r'\b(?:BX|BXS)\b',s,flags=re.I)[0])
out=root/'explora/pruebas'
rows=json.loads((out/'directori-categories.json').read_text('utf8'))
dates={n.get('id'):n.get('timestamp','')[:10] for n in ET.parse(root/'app/proyecto/geodatos/centro.osm').findall('node')}
with (root/'explora/Pendientes-B01.csv').open(encoding='utf-8-sig') as source:
    pending=[r for r in csv.DictReader(source,delimiter=';') if r['Tipo']=='Local']
assert len(pending)==39
counts=Counter()
with (out/'comercios-b01.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,delimiter=';')
    writer.writerow(['OSM','Edición OSM','Lote','Candidato','Resultado','Fichas municipales','Portales del mismo nombre'])
    for r in pending:
        name,addr=r['Lugar'].split(' · ')
        key=norm(name)
        matches={i:b for t,i,a,b in rows if key==norm(a)}
        same=[i for i,b in matches.items() if portal(b)==portal(addr)]
        status='portal coincidente' if same else 'portal distinto' if matches else 'sin nombre exacto'
        counts[status]+=1
        osm=r['Identificador']
        assert dates[osm]
        writer.writerow([osm,dates[osm],r['Lote'],r['Lugar'],status,','.join(matches),' | '.join(matches.values())])
        if matches: print(name,status,','.join(same or matches))
print(counts)
