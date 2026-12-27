// Observación en primera persona. Ejecutar tras trabajo/accesos_b01.mjs.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {execFileSync} from 'node:child_process'
import {walk} from '../app/proyecto/src/ciudad.js'
import {Streets} from '../explora/src/rutas.js'

const file = name=>new URL('../'+name,import.meta.url)
const read = name=>JSON.parse(readFileSync(file(name),'utf8').replace(/^\uFEFF/,''))
const fronts=read('explora/datos/frentes.json')
const paths=read('explora/pruebas/accesos-b01.json')
const atlas=read('atlas/datos/atlas.json')
const ring=atlas.zones.B01.rings[0].map(([x,y])=>[0,1].map(i=>
  (x-atlas.origin[0])*atlas.inv[0][i]+(y-atlas.origin[1])*atlas.inv[1][i]))
function inside(x,y) {
  let flag=false
  for(let i=0,j=ring.length-1;i<ring.length;j=i++) {
    const [u,v]=ring[i],[p,q]=ring[j]
    if((v>y)!==(q>y)&&x<u+(y-v)*(p-u)/(q-v))flag=!flag
  }
  return flag
}
let streets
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
const index=(x,y)=>(1000+Math.round(y*4))*3601+2400+Math.round(x*4)
const coords=i=>[(i%3601-2400)/4,(Math.floor(i/3601)-1000)/4]
const distance=([x,y],[a,b])=>Math.hypot(x-a,y-b)
const axis=(f,t)=>[f.x-f.dy*t,f.y+f.dx*t]

// Proyección horizontal. Rechazar cualquier otro segmento de fachada
// que corte el rayo y comprobar la máscara hasta el margen de la pared.
function visible(eye,target,near) {
  const [x,y]=eye, [u,v]=target, a=u-x,b=v-y
  for(const g of near) {
    const den=a*g.dx+b*g.dy
    if(Math.abs(den)<1e-8)continue
    const t=((g.x-x)*g.dx+(g.y-y)*g.dy)/den
    if(t>0 && t<.99999 && Math.abs((x+a*t-g.x)*g.dy-(y+b*t-g.y)*g.dx)<=g.w/2)return false
  }
  const len=distance(eye,target)
  for(let s=0;s<len-.8;s+=.05)if(!streets.free(x+s*a/len,y+s*b/len))return false
  return true
}
function poses(r) {
  const out=[]
  const family=fronts.filter(f=>f.ref===r.ref)
  for(const [i,f] of family.entries()) {
    const others=fronts.filter(g=>g!==f&&Math.hypot(g.x-f.x,g.y-f.y)<g.w/2+f.w/2+14)
    for(let j=-40;j<=40;j++)for(let k=-40;k<=40;k++){
      const x=Math.round(f.x*4+j)/4,y=Math.round(f.y*4+k)/4,eye=[x,y]
      const normal=(x-f.x)*f.dx+(y-f.y)*f.dy
      if(normal<1.25 || normal>9 || !streets.free(x,y)||!inside(x,y))continue
      for(const ratio of [0,-.2,.2,-.33,.33]){
        const t=ratio*f.w,objetivo=axis(f,t)
        const d=distance(eye,objetivo)
        if(normal/d<.68||d>10)continue
        const span=Math.min(f.w*.15,normal*.42)
        const rays=[-span,0,span].map(s=>axis(f,t+s))
        if(!rays.every(q=>visible(eye,q,others)))continue
        const yaw=Math.atan2(objetivo[0]-x,y-objetivo[1])
        const pitch=Math.atan2(Math.min(2.4,.29*d),d)
        const score=Math.abs(d-6)+6*(1-normal/d)+Math.abs(ratio)*3+
          (r.frente.numero===i+1?0:3)+(streets.pav[index(x,y)]?0:1.5)
        out.push({id:r.fichas[0],ref:r.ref,lote:r.lote,x,y,yaw,pitch,frente:i+1,objetivo,
          distancia:d,normal,rayos:rays,viario:!!streets.pav[index(x,y)],score})
      }
    }
  }
  return out.sort((a,b)=>a.score-b.score)
}

function run(p,path) {
  let pasos=0,metros=0,salto=0,fuera=0,z=streets.height(p.x,p.y)
  assert(distance([p.x,p.y],path[0])<1e-8 && streets.free(p.x,p.y) && Number.isFinite(z))
  for(const [x,y] of path.slice(1)) {
    while(Math.hypot(x-p.x,y-p.y)>1e-8) {
      const step=Math.min(.05,Math.hypot(x-p.x,y-p.y))
      const moved=walk(streets,p,Math.atan2(x-p.x,p.y-y),1,0,step)
      pasos++
      metros+=moved
      if(!streets.pav[index(p.x,p.y)])fuera+=moved
      if(moved<step-1e-10||!inside(p.x,p.y))return null
      const next=streets.height(p.x,p.y)
      assert(streets.free(p.x,p.y) && Number.isFinite(next))
      salto=Math.max(salto,Math.abs(z-next))
      z=next
    }
  }
  return {pasos,metros,salto,fuera}
}
function march(line) {
  const p={x:line[0][0],y:line[0][1]}
  const ida=run(p,line)
  if(!ida)return null
  const vuelta=run(p,line.toReversed())
  return vuelta ? {ida,vuelta}:null
}
// Buscar un enlace local desde el destino anterior, con preferencia
// por la capa de vía. No se modifica la topología de los ejes.
function connect(r,options,road) {
  const base=index(...r.destino)
  const start=[base,base-1,base+1,base-3601,base+3601].find(i=>
    (!road||streets.pav[i]) && streets.data[i] && inside(...coords(i)) &&
    march([r.destino,coords(i)]))
  if(start==null)return
  const queue=[start],parent=new Map([[start,0]])
  const posesAt=new Map()
  for(const o of options) {
    const end=index(o.x,o.y)
    if(!posesAt.has(end))posesAt.set(end,o)
  }
  for(let k=0;k<queue.length;k++) {
    const i=queue[k]
    for(const j of [i-1,i+1,i-3601,i+3601]){
      if(parent.has(j)||!streets.data[j]||(road&&!streets.pav[j]))continue
      const p=coords(j)
      if(distance(p,r.destino)>65||!inside(...p))continue
      parent.set(j,i)
      queue.push(j)
    }
  }
  for(const [end,o] of posesAt) {
    if(!parent.has(end))continue
    let d=0
    const part=[]
    for(let i=end;i!==start;i=parent.get(i)){
      const next=parent.get(i)-i
      if(next!==d)part.push(coords(i))
      d=next
    }
    part.push(coords(start))
    const ida=r.ida.concat(part.reverse())
    const prueba=march(ida)
    if(prueba)return {...o,ida,vuelta:ida.toReversed(),prueba,enlace:road?'vía':'rejilla libre'}
  }
}
function municipal(r) {
  const faces=read('app/proyecto/geodatos/origen.json')['Ajuntament · fachada y reloj'].faces
  const top=faces.flat().filter(p=>p[2]>18.3)
  assert(top.length)
  const objetivo=[0,1].map(i=>(Math.min(...top.map(p=>p[i]))+Math.max(...top.map(p=>p[i])))/2)
  const [x,y]=r.origen
  const distancia=distance(r.origen,objetivo)
  assert(streets.free(x,y)&&inside(x,y))
  return {x,y,yaw:Math.atan2(objetivo[0]-x,y-objetivo[1]),pitch:Math.atan2(7,distancia),objetivo,distancia}
}
const result=[]
for(const id of ['A-23','A-47','A-68','A-72']){
  const r=paths.find(p=>p.fichas.includes(id))
  const options=poses(r)
  assert(options.length,'Sin encuadre '+id)
  const approach=id==='A-68'?{...r,destino:r.ida[2],ida:r.ida.slice(0,3)}:r
  const best=connect(approach,options,true)??connect(approach,options,false)??{...options[0],ida:null,vuelta:null,prueba:null}
  if(id==='A-68')best.municipal=municipal(r)
  console.log(id,options.length,best.frente,best.x,best.y,best.distancia,best.enlace,best.prueba?.ida,best.municipal)
  result.push(best)
}
// Contraste independiente con los polígonos catastrales del atlas, incluso
// dentro de los últimos 80 cm que la rejilla reserva a la pared.
const shapes=JSON.parse(execFileSync('python',['-X','utf8','-c',`
import sys,json
sys.path.insert(0,'app/proyecto/geodatos/lib')
import numpy as np,shapely as sh
from pyproj import Transformer
atlas=json.load(open('atlas/datos/atlas.json',encoding='utf8'))
tr=Transformer.from_crs(4326,25831,always_xy=True).transform
def local(x,y):return ((np.array(tr(x,y)).T-atlas['origin'])@atlas['inv']).T
features=json.load(open('atlas/datos/cuerpos.geojson',encoding='utf8'))['features']
refs=[f['properties']['ref'] for f in features]
geoms=sh.transform([sh.geometry.shape(f['geometry']) for f in features],local,interleaved=False)
tree=sh.STRtree(geoms)
out=[]
for view in json.load(sys.stdin):
 eye=sh.Point(view['x'],view['y'])
 rays=[]
 for end in view['rayos']:
  target=sh.Point(end)
  length=eye.distance(target)
  point=target.coords[0]
  extend=np.asarray(point)+(np.asarray(point)-eye.coords[0])*.25/length
  line=sh.LineString([eye,extend])
  contacts=[]
  for i in tree.query(line,predicate='intersects'):
   hit=geoms[i].intersection(line)
   contacts.append([refs[i],eye.distance(hit)])
  rays.append(dict(longitud=length,contactos=sorted(contacts,key=lambda v:v[1])))
 out.append(rays)
print(json.dumps(out))
`],{input:JSON.stringify(result),cwd:file(''),encoding:'utf8'}))
for(const [i,r] of result.entries()) {
  r.huellas=shapes[i]
  for(const h of r.huellas) {
    const [ref,d]=h.contactos[0]??[]
    assert.equal(ref,r.ref)
    assert(Math.abs(d-h.longitud)<.25)
  }
}
writeFileSync(file('explora/pruebas/observacion-b01.json'),JSON.stringify(result)+'\n')
