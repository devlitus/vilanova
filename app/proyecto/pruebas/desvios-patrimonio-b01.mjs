/** Contrasta los mismos destinos del ensayo revisado. No recompila Explora. */
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {verificarMarcha} from './verificar-marcha-b01.mjs'
import {dist,file,json,origen,run,streets} from '../../../trabajo/accesos_b01.mjs'

const original=json('explora/pruebas/accesos-revisado-b01.json')
assert.equal(original.length,49)
assert.equal(new Set(original.map(r=>r.ref)).size,49)
const find=id=>original.find(r=>r.fichas.includes(id))
const norte=find('A-18').ida[1],sur=find('A-36').ida[2]
const oeste=[origen,[-3.25,9.75],norte,[-38,-3],sur]
function alternative({ida, destino, fichas:[id]}) {
  // El primer giro se orienta hacia la celda viaria más próxima a P01.
  if(id==='A-68')return [...oeste,[-17,-13],[-4.75,-10.5],[-2.25,-13.75],destino]
  if(['A-36','A-37','A-38','A-39','A-40','A-41','A-80'].includes(id)){
    assert.deepEqual(ida[2],sur)
    return [...oeste,...ida.slice(3)]
  }
  assert.deepEqual(ida[1],norte)
  const xy=[...oeste.slice(0,3),...ida.slice(2)]
  if(id==='A-18')xy.splice(-1,0,[35.8,296.5])
  // walk ensaya X antes que Y. Evitar el roce con el límite en esos subpasos.
  if(id==='A-47')xy.splice(-1,0,[destino[0]+.5,destino[1]])
  if(id==='A-73')xy.splice(-2,1,[54,200.5])
  if(id==='A-21'){
    assert.deepEqual(xy.at(-5),[-20,322.75])
    xy.splice(-4,3,[2,321])
  }
  return xy
}

const paved=(x,y)=>!!streets.pav[(1000+Math.round(y*4))*3601+2400+Math.round(x*4)]
// Medida continua de la polilínea, independiente del redondeo de los pasos.
function gaps(path){
  const holes=[]
  let length=0
  for(let i=1;i<path.length;i++){
    const a=path[i-1],b=path[i],d=dist(a,b),cuts=[0,1]
    for(let j=0;j<2;j++){
      const lo=Math.min(a[j],b[j]),hi=Math.max(a[j],b[j])
      for(let k=Math.floor(lo*4+.5);(k+.5)/4<hi;k++)
        cuts.push(((k+.5)/4-a[j])/(b[j]-a[j]))
    }
    cuts.sort((u,v)=>u-v)
    for(let j=1;j<cuts.length;j++){
      const u=cuts[j-1],v=cuts[j]
      if(v-u<1e-12)continue
      const p=a.map((x,k)=>x+(b[k]-x)*(u+v)/2)
      assert(streets.free(...p),'Celda ocupada '+p)
      if(paved(...p))continue
      const start=length+u*d, end=length+v*d
      if(holes.length && start-holes.at(-1).end<1e-8)holes.at(-1).end=end
      else holes.push({start,end})
    }
    length+=d
  }
  return holes.map(h=>({...h,metres:h.end-h.start}))
}
const paths=original.map(r=>{
  assert.deepEqual(r.ida[0],origen)
  assert.deepEqual(r.ida.at(-1),r.destino)
  assert.deepEqual(r.vuelta,r.ida.toReversed())
  const xy=alternative(r)
  assert.deepEqual(xy[0],origen)
  assert.deepEqual(xy.at(-1),r.destino)
  const p={x:origen[0],y:origen[1]}
  const ida=run(p,xy,true)
  assert(dist([p.x,p.y],r.destino)<1e-8)
  const vuelta=run(p,xy.toReversed(),true)
  assert(dist([p.x,p.y],origen)<1e-8)
  assert.equal(ida.choques+vuelta.choques+ida.exterior+vuelta.exterior,0)
  const huecos=gaps(xy)
  assert.equal(huecos[0].start,0)
  assert.equal(huecos.length,paved(...r.destino)?1:2)
  if(huecos.length===2)assert(Math.abs(huecos[1].end-ida.metros)<1e-6)
  for(const key of ['ida','vuelta'])assert(({ida,vuelta})[key].fuera<=r.prueba[key].fuera+.05)
  assert(ida.fuera+vuelta.fuera<r.prueba.ida.fuera+r.prueba.vuelta.fuera)
  return {ref:r.ref,fichas:r.fichas,destino:r.destino,xy,ida,vuelta,huecos,anteriores:gaps(r.ida)}
})

function summary(rows){
  const tests=rows.flatMap(r=>[r.ida,r.vuelta])
  const sum=k=>tests.reduce((n,t)=>n+t[k],0)
  return {trayectos:tests.length,pasos:sum('pasos'),metros:sum('metros'),fuera:sum('fuera'),
    geometria:rows.reduce((n,r)=>n+2*r.huecos.reduce((m,h)=>m+h.metres,0),0),
    salto:Math.max(...tests.map(t=>t.salto)),choques:sum('choques')}
}
const antes=summary(original.map((r,i)=>({...r.prueba,huecos:paths[i].anteriores})))
const despues=summary(paths)
assert.equal(antes.fuera.toFixed(2),'318.66')
assert(despues.fuera<65)
console.log({antes,despues})

const cases=[...original.map(r=>({ref:r.ref,xy:r.ida,...r.prueba})),...paths]
const result={...await verificarMarcha(cases),antes,despues,paths}
writeFileSync(file('explora/pruebas/desvios-patrimonio-b01.json'),JSON.stringify(result,null,2)+'\n')
