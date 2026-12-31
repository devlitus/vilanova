from pathlib import Path
import csv, collections
root=Path(__file__).resolve().parents[1]
def rows(relative):
    with (root/relative).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,delimiter=';'))
# Selección de direcciones históricas para contraste. Los números de rango
# solo se buscan en sus extremos. Los sufijos no se suprimen.
candidates={
 'PZ LLARGA':{18:'1'},'PZ COLS':{19:'1-3',50:'14-15',74:'1',79:'12'},
 'CL MAJOR':{17:'30-32',20:'47',24:'54-56'},
 'CL SANT ANTONI':{21:'2',22:'5',23:'13',25:'18-20'},'CL LLUNA':{26:'1'},
 'CL ESGLESIA':{27:'14-16'},'CL COMERÇ':{30:'4-6'},
 'RB PRINCIPAL':{31:'2BIS',32:'4-6',33:'8',34:'7',35:'17',36:'76',37:'82',38:'61',39:'94',40:'65',41:'104',42:'114-116'},
 'CL SANT JOSEP':{47:'14',55:'5'},'PZ COTXES':{48:'7',52:'3',53:'6',54:'4-5'},
 'CL SANT JOAN':{49:'31-33',64:'18',65:'37'},'PZ VILA':{51:'12',68:'7'},
 'CL CAPUTXINS':{56:'7',75:'25-27',76:'29'},'CL SANT GERVASI':{57:'74',69:'36-38',70:'62',78:'41'},
 'PZ MIRO DE MONTGROS':{58:'1'},'CL MIGUEL DE CERVANTES':{59:'3'},
 'CL AIGUA':{61:'23-25',63:'27-29'},'CL SANT SEBASTIA':{62:'7BIS'},'CL SANT GREGORI':{66:'9'},
 'CL LLIBERTAT':{67:'109-111',90:'37'},'CL PADUA':{71:'17',72:'14',73:'18'},
 'CL PROVIDENCIA':{77:'1'},'CL ESCOLAPIS':{80:'3'},'CL CORREU':{91:'89'}
}
addresses=rows('atlas/datos/direcciones.csv')
fronts=collections.Counter(r['ref'] for r in rows('fachadas/Frentes.csv'))
out=[]
for street,items in candidates.items():
    for code,numbers in items.items():
        for number in numbers.split('-'):
            matches=[r for r in addresses if r['via']==street and r['numero'].replace(' ','').upper()==number]
            local=[r for r in matches if r['zona']=='B01']
            for r in local:
                out.append([code,street,number,r['ref'],r['tesela'],fronts[r['ref']],r['X'],r['Y'],'candidato'])
            if not local:
                out.append([code,street,number,'','','','','','fuera de B01' if matches else 'sin coincidencia exacta'])
out.sort()
with (root/'explora/pruebas/patrimonio-b01.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,delimiter=';')
    writer.writerow(['Ficha A','Via','Portal','Ref','Lote','Frentes','X','Y','Resultado'])
    writer.writerows(out)
print(len({r[0] for r in out}),collections.Counter(r[-1] for r in out))
print('Con candidato, fincas y sin frente',len({r[0] for r in out if r[3]}),len({r[3] for r in out if r[3]}),[r[0] for r in out if r[3] and not r[5]])
print('Sin candidato',sorted({r[0] for r in out}-{r[0] for r in out if r[3]}))

# Mantener el cruce literal para reproducir los ensayos históricos.
# A-74 se consulta por la dirección del directorio municipal, ficha 2552.
revised=[r.copy() for r in out]
foment,=[r for r in revised if r[0]==74]
assert foment[1:4]==['PZ COLS','1','3249519CF9634N']
address,=[a for a in addresses if a['zona']=='B01' and a['via']=='CL SANTA MADRONA' and a['numero']=='1']
ref=address['ref']
assert ref=='3348101CF9634N'
assert any(a['via']=='PZ COLS' and a['numero']=='10B' and a['ref']==ref for a in addresses)
foment[1:8]=[address['via'],address['numero'],ref,address['tesela'],fronts[ref],address['X'],address['Y']]
assert len({r[3] for r in revised if r[3]})==49
with (root/'explora/pruebas/patrimonio-revisado-b01.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,delimiter=';')
    writer.writerow(['Ficha A','Via','Portal','Ref','Lote','Frentes','X','Y','Resultado'])
    writer.writerows(revised)
