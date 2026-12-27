// Diagnóstico local de dos encuentros de B01. No cambia la rejilla del juego.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {readFileSync,writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {Streets} from '../explora/src/rutas.js'
import {distance,walk} from '../app/proyecto/src/ciudad.js'

const root=new URL('../',import.meta.url)
const read=name=>JSON.parse(readFileSync(new URL(name,root),'utf8').replace(/^\uFEFF/,''))
const tramos=read('explora/pruebas/tramos-b01.json')
const atlas=read('atlas/datos/atlas.json')
const osm=read('global/fuentes/ejes.json')
const passage=osm.elements.find(e=>e.type==='way' && e.id===802728494)
assert.equal(passage.tags.tunnel,'building_passage')
const ring=atlas.zones.B01.rings[0].map(([x,y])=>[0,1].map(i=>
  (x-atlas.origin[0])*atlas.inv[0][i]+(y-atlas.origin[1])*atlas.inv[1][i]))
function inside(x,y) {
  let flag=false
  for(let i=0,j=ring.length-1;i<ring.length;j=i++){
    const [u,v]=ring[i],[p,q]=ring[j]
    if((v>y)!==(q>y)&&x<u+(y-v)*(p-u)/(q-v))flag=!flag
  }
  return flag
}
let streets,base
globalThis.window={pack(id,meta,s){
  const bin=gunzipSync(Buffer.from(s,'base64'))
  let off=0
  const data=meta.map(([,len])=>{
    const start=bin.byteOffset+off
    off+=(len+3)&~3
    return bin.buffer.slice(start,start+len)
  })
  base=new Uint8Array(data[0]).slice()
  streets=new Streets(data)
}}
await import('../explora/datos/negocios.js')
await import('../explora/datos/base.js')
const index=([x,y])=>(1000+Math.round(y*4))*3601+2400+Math.round(x*4)
const point=([x,y])=>({x,y})
const tr=id=>tramos.find(t=>t.id==='B01-'+id).xy
const cotxes=tr('T2010-704378458-01'),eulalia=tr('T2010-704378459-01')
const ponent=tr('T2011-151043682-02'),portal=tr('T2011-802728494-01'),llevant=tr('T2011-802728495-01')
assert.deepEqual(cotxes[0],eulalia.at(-1))
assert.deepEqual(ponent.at(-1),portal[0])
assert.deepEqual(portal.at(-1),llevant[0])
const nodos=[
  ['N6614884063',cotxes[0],'3347601CF9634N_part4'],
  ['N7508913937',portal[0],'3349309CF9634N_part3'],
  ['N7508913938',llevant[0],'3349309CF9634N_part3']
]
// Reproducir el pintado de la huella exterior y el margen de barrio.py en
// cada celda de enlace. Distancia negativa cuando el punto está dentro.
const huellas=JSON.parse(execFileSync('python',['-X','utf8','-c',`
import sys,json
sys.path.insert(0,'app/proyecto/geodatos/lib')
import numpy as np,shapely as sh
from pyproj import Transformer
from PIL import Image,ImageDraw
atlas=json.load(open('atlas/datos/atlas.json',encoding='utf8'))
tr=Transformer.from_crs(4326,25831,always_xy=True).transform
def local(x,y):return ((np.array(tr(x,y)).T-atlas['origin'])@atlas['inv']).T
features=json.load(open('atlas/datos/cuerpos.geojson',encoding='utf8'))['features']
out=[]
for nodo,xy,ref in json.load(sys.stdin):
 f=next(e for e in features if e['properties']['id']==ref)
 g=sh.transform(sh.geometry.shape(f['geometry']),local,interleaved=False)
 p=sh.Point(xy)
 mask=Image.new('L',(3601,3601))
 def px(q):return np.rint((np.array(q)+[600,250])*4).astype(int)
 ImageDraw.Draw(mask).polygon(px(g.exterior.coords).flatten().tolist(),fill=1)
 x,y=px(xy)
 cells=[i*i+j*j for i in (-1,0,1) for j in (-1,0,1) if mask.getpixel((x+i,y+j))]
 out.append(dict(nodo=nodo,xy=xy,cuerpo=ref,distancia_m=g.boundary.distance(p)*(-1 if g.contains(p) else 1),
                 distancia_celdas=min(cells)**.5 if cells else None))
print(json.dumps(out))
`],{input:JSON.stringify(nodos),cwd:root,encoding:'utf8'}))
for(const h of huellas){
  assert(h.distancia_celdas!==null && h.distancia_celdas<=1.42)
  assert.equal(base[index(h.xy)],0)
  assert(!streets.free(...h.xy))
}

// Componente de celdas libres de 25 cm sobre la capa viaria de Explora.
// La pertenencia al barrio se comprueba en el centro de cada celda.
function redVial(a,b){
  const start=index(a), end=index(b)
  const valid=i=>streets.pav[i] && streets.data[i] &&
    inside((i%3601-2400)/4,(Math.floor(i/3601)-1000)/4)
  assert(valid(start)&&valid(end))
  const seen=new Uint8Array(streets.data.length)
  const queue=[start]
  seen[start]=1
  for(let k=0;k<queue.length;k++){
    const i=queue[k]
    if(i===end)return {conectada:true}
    for(const j of [i-1,i+1,i-3601,i+3601]){
      if(seen[j]||!valid(j))continue
      seen[j]=1
      queue.push(j)
    }
  }
  return {conectada:false,celdas:queue.length}
}

function marcha(path){
  const p=point(path[0])
  let pasos=0,metros=0,fueraDeVia=0,salto=0,z=streets.height(p.x,p.y)
  assert(streets.free(p.x,p.y)&&inside(p.x,p.y))
  for(const q of path.slice(1).map(point)){
    while(distance(p,q)>1e-8){
      const step=Math.min(.05,distance(p,q))
      const moved=walk(streets,p,Math.atan2(q.x-p.x,p.y-q.y),1,0,step)
      assert(moved>=step-1e-10 && streets.free(p.x,p.y) && inside(p.x,p.y))
      const next=streets.height(p.x,p.y)
      assert(Number.isFinite(next))
      salto=Math.max(salto,Math.abs(next-z))
      z=next
      pasos++
      metros+=moved
      if(!streets.pav[index([p.x,p.y])])fueraDeVia+=moved
    }
  }
  return {pasos,metros,fueraDeVia,salto,error:distance(p,point(path.at(-1)))}
}
// Recorridos de ensayo definidos con vértices libres a ambos lados de la obstrucción.
const ensayos=[
  {nombre:'Cotxes y Santa Eulàlia',xy:[cotxes.at(-1),[17.75,86.5],eulalia[0]]},
  {nombre:'Sant Antoni',xy:[ponent[0],ponent[1],[14.75,319.25],[14.75,294],[16.75,291.5],
    [16.75,290],[20,290],[33.5,293.5],[34.25,295],[32,315],[31.25,319.5],llevant.at(-1)]}
]
for(const t of ensayos){
  t.ida=marcha(t.xy)
  t.vuelta=marcha(t.xy.toReversed())
  t.redVial=redVial(t.xy[0],t.xy.at(-1))
}
const resultado={fechaOSM:osm.osm3s.timestamp_osm_base,paso:passage.tags.tunnel,huellas,ensayos}
const report=JSON.stringify(resultado,null,2)+'\n'
writeFileSync(new URL('explora/pruebas/encuentros-b01.json',root),report)
console.log(report)
