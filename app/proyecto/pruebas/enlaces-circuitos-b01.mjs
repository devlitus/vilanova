/** Conexiones desde un extremo de C01 hasta un punto de cada grupo secundario. */
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {circuits} from './circuitos-b01.mjs'
import {verificarMarcha} from './verificar-marcha-b01.mjs'
import {dist,file,inside,json,project,run,streets} from '../../../trabajo/accesos_b01.mjs'
import {routeB01} from '../../../trabajo/guia_interior_b01.mjs'

const source=name=>'explora/pruebas/'+name+'-b01'
const entries=name=>json(source(name)+'.json')
function table(name){
  const [head,...rows]=readFileSync(file(source(name)+'.csv'),'utf8').replace(/^\uFEFF/,'').trim().split(/\r?\n/)
  const keys=head.split(';')
  return rows.map(line=>{
    const data=line.split(';')
    assert.equal(data.length,keys.length)
    return Object.fromEntries(keys.map((k,i)=>[k,data[i]]))
  })
}
const tramos=entries('tramos')
const {groups,edges}=circuits(tramos,entries('alternativas'),table('perfiles-tramos'),table('nodos'))
assert.equal(groups.length,15)
assert.equal(groups[0].steps.length/2,625)
const members=groups.map(g=>edges.filter(e=>g.steps.some(s=>s.id===e.id)))
const endpoints=members.map(items=>[...new Map(items.flatMap(e=>
  [e.xy[0],e.xy.at(-1)].map(p=>[String(p),p]))).values()])
const object=([x,y])=>({x,y})
const restricted=tramos.filter(t=>t.acceso==='restringido')
assert.equal(restricted.length,34)
const segments=restricted.flatMap(t=>t.xy.slice(1).map((b,i)=>[t.xy[i],b]))
const clearance=p=>Math.min(...segments.map(([a,b])=>dist(p,project(p,a,b))))
const main=endpoints[0].filter(q=>inside(...q) && clearance(q)>2)

// Excluir celdas por la distancia de sus centros. Se contrasta después la línea
// completa y su separación exacta en trabajo/enlaces_circuitos_b01.py.
function mask(radius){
  const blocked=new Set()
  for(const [a,b] of segments){
    const lo=a.map((v,j)=>Math.floor((Math.min(v,b[j])-radius)*4))
    const hi=a.map((v,j)=>Math.ceil((Math.max(v,b[j])+radius)*4))
    for(let x=lo[0];x<=hi[0];x++)for(let y=lo[1];y<=hi[1];y++){
      const q=[x/4,y/4]
      if(dist(q,project(q,a,b))<=radius)blocked.add(y*3601+x)
    }
  }
  return {free:(x,y)=>streets.free(x,y)&&!blocked.has(Math.round(y*4)*3601+Math.round(x*4))}
}
const safe=mask(2.1),narrow=mask(.2)
const paved=([x,y])=>!!streets.pav[(1000+Math.round(y*4))*3601+2400+Math.round(x*4)]
const pavement={free:(x,y)=>safe.free(x,y)&&paved([x,y])}
function pavementGaps(path){
  const gaps=[]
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
      const [u,v]=[cuts[j-1],cuts[j]]
      if(v-u<1e-12 || paved(a.map((x,k)=>x+(b[k]-x)*(u+v)/2)))continue
      const start=length+u*d,end=length+v*d
      if(gaps.length && start-gaps.at(-1).fin<1e-8)gaps.at(-1).fin=end
      else gaps.push({inicio:start,fin:end})
    }
    length+=d
  }
  return gaps.map(({inicio,fin})=>({inicio,fin,metros:fin-inicio}))
}
const previous={
  6:entries('bolardos').ensayos.find(r=>r.id==='N6093975978-derecha').xy,
  14:entries('encuentros').ensayos[0].xy,
  15:entries('rodeo-sant-antoni').xy
}
const belongs=(i,p)=>members[i].filter(e=>e.xy.slice(1).some((b,j)=>
  dist(p,project(p,e.xy[j],b))<1e-8)).map(e=>e.id)
for(const {xy} of entries('continuidad')){
  for(const line of [xy,xy.toReversed()]){
    if(belongs(0,line[0]).length===0)continue
    for(let i=1;i<groups.length;i++){
      // Un extremo sobre el bolardo no comunica sus dos lados.
      if(!belongs(0,line.at(-1)).length)assert.equal(belongs(i,line.at(-1)).length,0)
    }
  }
}
const results=[]
function measure(xy,ref){
  const player=object(xy[0])
  const ida=run(player,xy,true)
  assert(ida && dist([player.x,player.y],xy.at(-1))<1e-8,ref)
  const vuelta=run(player,xy.toReversed(),true)
  assert(vuelta && dist([player.x,player.y],xy[0])<1e-8,ref)
  assert.equal(ida.choques+vuelta.choques+ida.exterior+vuelta.exterior,0,ref)
  return {ida,vuelta}
}
for(let i=1;i<groups.length;i++){
  const id=i+1,ref='C'+String(id).padStart(2,'0')
  let xy=previous[id],mode='previo'
  let busqueda
  if(!xy){
    // C08 solo tiene un extremo interior, en la propia restricción.
    const candidates=id===8?members[i].flatMap(e=>e.xy.slice(1,-1)):endpoints[i]
    const targets=candidates.filter(q=>inside(...q) && clearance(q)>.5)
    const pairs=targets.flatMap(q=>main.map(p=>({p,q,d:dist(p,q)})))
    pairs.sort((a,b)=>a.d-b.d)
    const propose=(grid,{p,q})=>routeB01(grid,object(p),object(q))?.corners.map(a=>[a.x,a.y])
    const first=pairs[0]
    let path=propose(safe,first)
    mode='exclusión 2,10 m'
    if(!path){
      assert([10,11,12].includes(id),ref)
      const extra=members[i].flatMap(e=>e.xy.slice(1).flatMap((b,j)=>[.25,.5,.75].map(t=>
        e.xy[j].map((x,k)=>x+(b[k]-x)*t))))
      const approaches=[...endpoints[i],...extra].filter(q=>inside(...q) && clearance(q)>.2)
      busqueda={origenes:main.length,destinos:approaches.length,pares:0}
      for(const q of approaches){
        for(const p of main){
          busqueda.pares++
          path=propose(narrow,{p,q})
          if(path)break
        }
        if(path)break
      }
      if(path)mode='exclusión 0,20 m'
      else{
        mode='diagnóstico sin exclusión'
        path=propose(streets,first)
      }
    }
    assert(path,ref)
    xy=path
    if([3,13].includes(id)){
      const score=({ida,vuelta})=>ida.fuera+vuelta.fuera
      const initial=measure(xy,ref)
      let best=initial
      busqueda={metrosIniciales:initial.ida.metros,fueraInicial:score(initial),
        huecosIniciales:pavementGaps(xy),pares:0,paresPavimentados:0}
      function consider(alternative){
        if(!alternative)return
        const test=measure(alternative,ref)
        if(test.ida.metros>initial.ida.metros*1.5 || score(test)>=score(best)-1e-6)return
        best=test
        xy=alternative
      }
      for(const q of targets){
        const ordered=pairs.filter(pair=>pair.q===q)
        const count=id===3?12:32
        for(const [index,pair] of ordered.entries()){
          if(index>=count && id===3)break
          if(paved(pair.p)&&paved(pair.q)){
            busqueda.paresPavimentados++
            consider(propose(pavement,pair))
          }
          if(index>=count)continue
          busqueda.pares++
          consider(propose(safe,pair))
        }
        if(id===13){
          const prefix=results.find(r=>r.ref==='C03').xy
          for(const grid of [pavement,safe]){
            const suffix=propose(grid,{p:prefix.at(-1),q})
            if(suffix)consider([...prefix,...suffix.slice(1)])
          }
        }
      }
    }
  }
  const desde=belongs(0,xy[0]),hasta=belongs(i,xy.at(-1))
  assert(desde.length && hasta.length && !belongs(0,xy.at(-1)).length,ref)
  results.push({ref,mode,desde,hasta,tramos:members[i].length,xy,busqueda,
    huecosViarios:pavementGaps(xy),...measure(xy,ref)})
}
const result={...await verificarMarcha(results),results}
writeFileSync(file(source('enlaces-circuitos')+'.json'),JSON.stringify(result,null,2)+'\n')
console.table(results.map(({ref,mode,tramos,ida,vuelta})=>({ref,mode,tramos,
  metros:ida.metros,fuera:ida.fuera+vuelta.fuera,pasos:ida.pasos+vuelta.pasos})))
