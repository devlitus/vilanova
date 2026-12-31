// Desde la raíz, tras patrimonio_b01.py, tramos_b01.py y marcha_tramos_b01.mjs.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {gunzipSync} from 'node:zlib'
import {walk} from '../app/proyecto/src/ciudad.js'
import {Streets} from '../explora/src/rutas.js'

export const file = name => new URL('../'+name,import.meta.url)
const read = name => readFileSync(file(name),'utf8').replace(/^\uFEFF/,'')
const tests = 'explora/pruebas/'
export const json = name => JSON.parse(read(name))
function csv(name) {
  const [head,...lines]=read(name).trimEnd().split(/\r?\n/)
  const keys=head.split(';')
  return lines.map(line=>{
    const values=line.split(';')
    assert.equal(values.length,keys.length,name)
    return Object.fromEntries(keys.map((k,i)=>[k,values[i]]))
  })
}
const table = name => csv(tests+name+'-b01.csv')
const names=new Map(table('detalle-tramos').map(r=>[r.ID,r.Nombre]))
const profiles=new Map(table('perfiles-tramos').map(r=>[r.Tramo,r]))
const detours=new Map(json(tests+'alternativas-b01.json').map(t=>[t.id,t.xy]))
const barriers=new Set(table('nodos').filter(n=>n.Barrera).map(n=>String([+n.X,+n.Y])))
export const origen=json('explora/datos/lugares.json').find(p=>p.id==='P01').walk.slice(0,2)
const atlas=json('atlas/datos/atlas.json')
const ring=atlas.zones.B01.rings[0].map(([x,y])=>[0,1].map(i=>
  (x-atlas.origin[0])*atlas.inv[0][i]+(y-atlas.origin[1])*atlas.inv[1][i]))
export function inside(x,y) {
  let flag=false
  for(let i=0,j=ring.length-1;i<ring.length;j=i++) {
    const [u,v]=ring[i],[p,q]=ring[j]
    if((v>y)!==(q>y)&&x<u+(y-v)*(p-u)/(q-v))flag=!flag
  }
  return flag
}
const roads={
  'CL SANTA MADRONA':'Carrer de Santa Madrona','CL MAJOR':'Carrer Major','PZ LLARGA':'Plaça Llarga','PZ COLS':'Plaça de les Cols',
  'CL SANT ANTONI':'Carrer de Sant Antoni','CL LLUNA':'Carrer de la Lluna',
  'CL ESGLESIA':"Carrer de l'Església",'CL COMERÇ':'Carrer del Comerç',
  'RB PRINCIPAL':'Rambla Principal','CL SANT JOSEP':'Carrer de Sant Josep',
  'PZ COTXES':'Plaça dels Cotxes','CL SANT JOAN':'Carrer de Sant Joan',
  'PZ VILA':'Plaça de la Vila','CL CAPUTXINS':'Carrer dels Caputxins',
  'CL SANT GERVASI':'Carrer de Sant Gervasi','CL MIGUEL DE CERVANTES':'Carrer de Miguel de Cervantes',
  'CL AIGUA':"Carrer de l'Aigua",'CL PADUA':'Carrer de Pàdua','CL ESCOLAPIS':'Carrer dels Escolapis'
}

export let streets
globalThis.window={pack(id,meta,s){
  assert.equal(id,'base')
  const bin=gunzipSync(Buffer.from(s,'base64'))
  let off=0
  streets=new Streets(meta.map(([,len])=>{
    const start=bin.byteOffset+off
    off+=(len+3)&~3
    return bin.buffer.slice(start,start+len)
  }))
}}
await import('../explora/datos/negocios.js')
await import('../explora/datos/base.js')

export const dist=([x,y],[u,v])=>Math.hypot(x-u,y-v)
export function project([x,y],[a,b],[c,d]) {
  const u=c-a,v=d-b
  const f=Math.max(0,Math.min(1,((x-a)*u+(y-b)*v)/(u*u+v*v||1)))
  return [a+f*u,b+f*v]
}
const withinB01={free:(x,y)=>inside(x,y) && streets.free(x,y)}
export function run(p,path,limitToB01=false) {
  const grid=limitToB01?withinB01:streets
  let pasos=0,choques=0,metros=0,salto=0,fuera=0,exterior=0,z=streets.height(p.x,p.y)
  assert(dist([p.x,p.y],path[0])<1e-8 && grid.free(p.x,p.y) && Number.isFinite(z))
  for(const [x,y] of path.slice(1)) {
    while(Math.hypot(x-p.x,y-p.y)>1e-8) {
      const step=Math.min(.05,Math.hypot(x-p.x,y-p.y))
      const moved=walk(grid,p,Math.atan2(x-p.x,p.y-y),1,0,step)
      pasos++
      metros+=moved
      if(!inside(p.x,p.y))exterior+=moved
      if(!streets.pav[(1000+Math.round(p.y*4))*3601+2400+Math.round(p.x*4)])fuera+=moved
      if(moved<step-1e-10) choques++
      if(moved<1e-10) return null
      const next=streets.height(p.x,p.y)
      assert(grid.free(p.x,p.y) && Number.isFinite(next))
      salto=Math.max(salto,Math.abs(z-next))
      z=next
    }
  }
  return {pasos,choques,metros,salto,fuera,exterior}
}

// Conectar solo extremos originales del grafo. Conservar dentro de cada
// arista los vértices ensayados, incluidos los desvíos del controlador.
export function network({requireRoundTrip=false,limitToB01=false}={}) {
const graph=new Map(),edges=[]
function add(id,xy) {
  const key=String(xy[0])
  if(!graph.has(key))graph.set(key,[])
  const length=xy.slice(1).reduce((sum,p,i)=>sum+dist(p,xy[i]),0)
  graph.get(key).push({id,xy,length})
}
for(const t of json(tests+'tramos-b01.json')) {
  const result=profiles.get(t.id).Resultado
  if(t.acceso==='restringido' || !(result==='Directo'||detours.has(t.id)))continue
  const xy=result==='Directo'?t.xy:detours.get(t.id)
  if(result!=='Aproximación'){
    assert.deepEqual(xy[0],t.xy[0])
    assert.deepEqual(xy.at(-1),t.xy.at(-1))
  }
  if(barriers.has(String(xy[0]))||barriers.has(String(xy.at(-1))))continue
  if(requireRoundTrip && result==='Aproximación')continue
  if(limitToB01 && !lineIsClear(xy,true))continue
  edges.push({id:t.id,xy,name:names.get(t.id),access:t.acceso,detour:detours.has(t.id)})
  add(t.id,xy)
  add(t.id,xy.toReversed())
}
// Conexión libre del punto de aparición P01 a los ejes interiores de la plaza.
for(const e of edges.filter(e=>e.name===roads['PZ VILA'])) {
  for(let i=1;i<e.xy.length;i++) {
    const q=project(origen,e.xy[i-1],e.xy[i])
    if(dist(origen,q)>15)continue
    const line=[origen,q]
    if(lineIsClear(line,limitToB01)){
      add(e.id,[...line,...e.xy.slice(0,i).reverse()])
      add(e.id,[...line,...e.xy.slice(i)])
    }
  }
}
const paths=new Map([[String(origen),{metres:0,line:[origen],ids:[]}]])
const pending=new Set(paths.keys())
while(pending.size) {
  const key=[...pending].reduce((a,b)=>paths.get(a).metres<paths.get(b).metres?a:b)
  pending.delete(key)
  const last=paths.get(key)
  for(const e of graph.get(key)||[]) {
    const end=String(e.xy.at(-1)),metres=last.metres+e.length
    if(paths.has(end) && paths.get(end).metres<=metres)continue
    paths.set(end,{metres,line:last.line.concat(e.xy.slice(1)),ids:[...last.ids,e.id]})
    pending.add(end)
  }
}
return {edges,paths}
}

export function lineIsClear(line,limitToB01=false) {
  return [line,line.toReversed()].every(path=>{
    const [x,y]=path[0]
    return streets.free(x,y) && (!limitToB01 || inside(x,y)) &&
      run({x,y},path,limitToB01)?.choques===0
  })
}

function patrimonio(){
const suffix=process.argv.includes('--revisado')?'-revisado':''
const entries=table('patrimonio'+suffix)
const fronts=csv('fachadas/Frentes.csv')
const buildings=new Map(csv('atlas/datos/edificios.csv').filter(r=>r.zona==='B01').map(r=>[r.ref,'B01-'+r.tesela]))
const {edges,paths}=network()

function approach(row) {
  const address=[+row.X,+row.Y],options=[]
  const ff=fronts.filter(f=>f.ref===row.Ref)
  const near=ff.map(f=>{
    const x=+f.x,y=+f.y,dx=+f.dx,dy=+f.dy,w=f.w/2
    const q=project(address,[x-w*dy,y+w*dx],[x+w*dy,y-w*dx])
    return {q,dx,dy}
  }).sort((a,b)=>dist(a.q,address)-dist(b.q,address))[0]
  // La pieza singular de Vila 12 y la fachada opuesta de Vila 7 requieren
  // una referencia de calle independiente de los módulos.
  const target=near && row.Via!=='PZ VILA' ?
    [near.q[0]+1.5*near.dx,near.q[1]+1.5*near.dy]:address
  assert(roads[row.Via],row.Via)
  for(const e of edges) {
    for(let i=1;i<e.xy.length;i++){
      const q=project(target,e.xy[i-1],e.xy[i])
      const gap=dist(q,target)
      if(gap>95)continue
      const to=[q]
      if(gap<=15 && streets.free(...target) && [[q,target],[target,q]].every(l=>run({x:l[0][0],y:l[0][1]},l)?.choques===0))to.push(target)
      for(const tail of [e.xy.slice(0,i),e.xy.slice(i).reverse()]) {
        const path=paths.get(String(tail[0]))
        if(!path)continue
        const line=path.line.concat(tail.slice(1),to).filter((p,i,l)=>!i||dist(p,l[i-1])>1e-8)
        // El extremo de Llarga sobresale del límite. Conservar el destino
        // y enlazar desde el vértice anterior si el cruce es libre en ambos sentidos.
        if(suffix && row.Ref==="3349806CF9634N" && !inside(...q) && to.length===2){
          if(line.length<3 || dist(line.at(-2),q)>1e-8 || !lineIsClear([line.at(-3),target],true))continue
          line.splice(-2,1)
        }
        const length=line.slice(1).reduce((sum,p,j)=>sum+dist(p,line[j]),0)
        const score=dist(target,to.at(-1))+(e.name===roads[row.Via]?0:1)+gap*.02
        options.push({id:e.id,line,length,score,ids:[...new Set([...path.ids,e.id])],gap:dist(line.at(-1),address)})
      }
    }
  }
  const best=options.sort((a,b)=>a.score-b.score||a.length-b.length)[0]
  assert(best,row.Ref)
  const {line:ida,ids:tramos,id:eje}=best
  const destino=ida.at(-1),vuelta=ida.toReversed()
  const p={x:origen[0],y:origen[1]}
  const a=run(p,ida)
  assert(a,'Ida bloqueada '+row.Ref)
  const b=run(p,vuelta)
  assert(b,'Vuelta bloqueada '+row.Ref)
  assert.equal(ff.length,+row.Frentes)
  const lote=buildings.get(row.Ref)
  assert(lote && ff.every(f=>f.lot===lote))
  const frente=ff.map((f,i)=>{
    const x=+f.x,y=+f.y,dx=+f.dx,dy=+f.dy,w=f.w/2
    const q=project(destino,[x-w*dy,y+w*dx],[x+w*dy,y-w*dx])
    const normal=(destino[0]-x)*dx+(destino[1]-y)*dy
    return {numero:i+1,xy:q,distancia:dist(destino,q),normal}
  }).sort((a,b)=>a.distancia-b.distancia)[0]??null
  const estimados=tramos.filter(id=>profiles.get(id).Acceso==='estimado')
  const desvios=tramos.filter(id=>detours.has(id))
  return {ref:row.Ref,lote,loteDireccion:'B01-'+row.Lote,fichas:entries.filter(r=>r.Ref===row.Ref).map(r=>'A-'+r['Ficha A']),
    via:row.Via,portal:row.Portal,origen,destino,ida,vuelta,eje,nombreEje:names.get(eje),
    mismaVia:names.get(eje)===roads[row.Via],tramos,estimados,desvios,
    distanciaDireccion:best.gap,frente,prueba:{ida:a,vuelta:b}}
}
const routes=new Map()
for(const row of entries.filter(r=>r.Ref)) {
  if(!routes.has(row.Ref))routes.set(row.Ref,approach(row))
  const r=routes.get(row.Ref)
  assert.equal(r.via,row.Via)
  assert.equal(r.portal,row.Portal)
}
const list=[...routes.values()]
const fmt=x=>x==null?'':x.toFixed(5)
const close=r=>r.frente?.normal>0 && r.frente.distancia<=1.51
const header='Ficha;Vía;Portal;Referencia;Lote finca;Lote dirección;Contraste;Último eje;Nombre eje;X;Y;Distancia dirección m;Frente ordinal;Distancia frente m;Ejes estimados;Ida m;Vuelta m;Pasos;Colisiones;Salto máximo m;Fuera de vía ida m;Fuera de vía vuelta m;Exterior B01 ida m;Exterior B01 vuelta m'
const out=[header]
for(const row of entries){
  const r=routes.get(row.Ref)
  const fields=['A-'+row['Ficha A'],row.Via,row.Portal,row.Ref]
  if(!r)fields.push('','',row.Resultado,...Array(header.split(';').length-7).fill(''))
  else {
    const {ida:a,vuelta:b}=r.prueba
    fields.push(r.lote,r.loteDireccion,!r.frente?'Sin módulo':!close(r)?'Solo entorno':
      r.mismaVia?'Frente candidato':'Frente desde otro eje',r.eje,r.nombreEje,
      ...r.destino.map(fmt),fmt(r.distanciaDireccion),r.frente?.numero,fmt(r.frente?.distancia),
      r.estimados.length,fmt(a.metros),fmt(b.metros),a.pasos+b.pasos,a.choques+b.choques,
      fmt(Math.max(a.salto,b.salto)),fmt(a.fuera),fmt(b.fuera),fmt(a.exterior),fmt(b.exterior))
  }
  assert.equal(fields.length,header.split(';').length)
  out.push(fields.join(';'))
}
writeFileSync(file(tests+'accesos'+suffix+'-b01.json'),JSON.stringify(list)+'\n')
writeFileSync(file(tests+'accesos'+suffix+'-b01.csv'),'\ufeff'+out.join('\r\n')+'\r\n')
const results=list.flatMap(r=>Object.values(r.prueba))
const sum=key=>results.reduce((n,r)=>n+r[key],0)
console.log({consultas:entries.length,fincas:list.length,frentes:list.filter(close).length,
  trayectos:results.length,pasos:sum('pasos'),metros:sum('metros'),choques:sum('choques'),
  salto:Math.max(...results.map(r=>r.salto)),fuera:sum('fuera'),exterior:sum('exterior')})
for(const r of list)if(r.prueba.ida.exterior+r.prueba.vuelta.exterior)console.log(r.fichas,r.prueba)
}

if(process.argv[1] && pathToFileURL(process.argv[1]).href===import.meta.url)patrimonio()
