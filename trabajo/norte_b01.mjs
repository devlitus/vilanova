import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {walk} from '../app/proyecto/src/ciudad.js'
import {dist, file, inside, json, origen, project, run, streets} from './accesos_b01.mjs'

const allLots=process.argv.includes('--todos')
const targets=json('explora/datos/puntos.json').filter(p=>allLots?p.lot.startsWith('B01-T'):['B01-T1912','B01-T2012'].includes(p.lot))
assert.equal(targets.length,allLots?13:2)
const axes=json('explora/pruebas/tramos-b01.json')
// La llegada T1911 está a 1,942 m de un eje restringido.
const resolution=.25, exclusion=allLots?1.9:2, axisRadius=3, binSize=8, unpavedCost=12
const atlas=json('atlas/datos/atlas.json')
const ring=atlas.zones.B01.rings[0].map(([x,y])=>[0,1].map(i=>
  (x-atlas.origin[0])*atlas.inv[0][i]+(y-atlas.origin[1])*atlas.inv[1][i]))
const min=origen.map((_,i)=>Math.floor(Math.min(...ring.map(p=>p[i]))/resolution)*resolution)
const max=origen.map((_,i)=>Math.ceil(Math.max(...ring.map(p=>p[i]))/resolution)*resolution)
const [width,height]=max.map((v,i)=>Math.round((v-min[i])/resolution)+1)
const index=([x,y])=>Math.round((y-min[1])/resolution)*width+Math.round((x-min[0])/resolution)
const point=i=>[min[0]+(i%width)*resolution,min[1]+Math.floor(i/width)*resolution]
const hasPavement=(x,y)=>Boolean(streets.pav[(1000+Math.round(y*4))*3601+2400+Math.round(x*4)])
const key=(x,y)=>x+1000*y
const buckets=new Map()
for(const axis of axes){
  for(let i=1;i<axis.xy.length;i++){
    const a=axis.xy[i-1],b=axis.xy[i]
    for(let x=Math.floor((Math.min(a[0],b[0])-axisRadius)/binSize);
      x<=Math.floor((Math.max(a[0],b[0])+axisRadius)/binSize);x++){
      for(let y=Math.floor((Math.min(a[1],b[1])-axisRadius)/binSize);
        y<=Math.floor((Math.max(a[1],b[1])+axisRadius)/binSize);y++){
        const k=key(x,y)
        if(!buckets.has(k))buckets.set(k,[])
        buckets.get(k).push({a,b,axis})
      }
    }
  }
}
const nearby=(x,y)=>buckets.get(key(Math.floor(x/binSize),Math.floor(y/binSize)))??[]
const toSegment=(p,segment)=>dist(p,project(p,segment.a,segment.b))
const grid={free:(x,y)=>inside(x,y) && streets.free(x,y) &&
  !nearby(x,y).some(s=>s.axis.acceso==='restringido' && toSegment([x,y],s)<exclusion)}
const restricted=axes.filter(t=>t.acceso==='restringido').flatMap(axis=>
  axis.xy.slice(1).map((b,i)=>({a:axis.xy[i],b,axis})))

function nearestRestricted(xy){
  let best={metros:Infinity,id:null}
  for(let i=1;i<xy.length;i++){
    const a=xy[i-1],b=xy[i],fixed=a[0]===b[0]?0:1,variable=1-fixed
    for(const segment of restricted){
      const {a:c,b:d,axis}=segment
      const t=(a[fixed]-c[fixed])/(d[fixed]-c[fixed])
      const intersection=c[variable]+t*(d[variable]-c[variable])
      const crossing=t>=0&&t<=1&&intersection>=Math.min(a[variable],b[variable])&&
        intersection<=Math.max(a[variable],b[variable])
      const distance=crossing?0:Math.min(toSegment(a,segment),toSegment(b,segment),
        dist(c,project(c,a,b)),dist(d,project(d,a,b)))
      if(distance<best.metros)best={metros:distance,id:axis.id}
    }
  }
  return best
}

class Heap{
  items=[]
  push(item){
    const a=this.items
    let i=a.length
    while(i>0){
      const p=(i-1)>>1
      if(a[p].priority<=item.priority)break
      a[i]=a[p]
      i=p
    }
    a[i]=item
  }
  pop(){
    const a=this.items,first=a[0],last=a.pop()
    if(!a.length)return first
    let i=0
    while(2*i+1<a.length){
      let child=2*i+1
      if(child+1<a.length && a[child+1].priority<a[child].priority)child++
      if(last.priority<=a[child].priority)break
      a[i]=a[child]
      i=child
    }
    a[i]=last
    return first
  }
}

// Los extremos y el punto medio pueden omitir una esquina estrecha del perímetro.
const cuts=new Map()
function touchesBoundary(x,y,u,v){
  const vertical=x===u, fixed=vertical?x:y
  const k=vertical?'x'+fixed:'y'+fixed
  if(!cuts.has(k)){
    const row=[]
    for(let i=1;i<ring.length;i++){
      const [a,b]=vertical?ring[i-1]:ring[i-1].toReversed()
      const [c,d]=vertical?ring[i]:ring[i].toReversed()
      if((a>fixed)!==(c>fixed))row.push(b+(fixed-a)*(d-b)/(c-a))
    }
    cuts.set(k,row)
  }
  const lo=vertical?Math.min(y,v):Math.min(x,u)
  return cuts.get(k).some(t=>t>=lo&&t<=lo+resolution)
}

const cell=new Uint8Array(width*height)
function state(i){
  if(i<0||i>=cell.length)return 1
  if(cell[i])return cell[i]
  const [x,y]=point(i)
  cell[i]=grid.free(x,y)?(hasPavement(x,y)?3:2):1
  return cell[i]
}

function find(destino){
  const start=index(origen),end=index(destino)
  assert.deepEqual(point(start),origen)
  assert(dist(point(end),destino)<=Math.SQRT2*resolution/2)
  assert(state(start)>1 && state(end)>1)
  const parent=new Int32Array(cell.length).fill(-1)
  const costs=new Float64Array(cell.length)
  const queue=new Heap()
  const heuristic=([x,y])=>Math.abs(x-destino[0])+Math.abs(y-destino[1])
  queue.push({i:start,cost:0,priority:heuristic(origen)})
  parent[start]=start
  let visited=0
  while(queue.items.length){
    const {i,cost}=queue.pop()
    if(cost!==costs[i])continue
    visited++
    if(i===end){
      const line=[]
      for(let j=end;j!==start;j=parent[j])line.push(point(j))
      line.push(origen)
      line.reverse()
      // Quitar vértices colineales. La comprobación de marcha conserva el paso máximo.
      const xy=line.filter((p,j)=>!j || j===line.length-1 ||
        (line[j-1][0]!==line[j+1][0] && line[j-1][1]!==line[j+1][1]))
      const [x,y]=xy.at(-1)
      if(x!==destino[0])xy.push([destino[0],y])
      if(y!==destino[1])xy.push(destino)
      return {xy,visited,cost}
    }
    const [x,y]=point(i),col=i%width
    const neighbors=[i-width,i+width]
    if(col>0)neighbors.push(i-1)
    if(col<width-1)neighbors.push(i+1)
    for(const j of neighbors){
      const kind=state(j)
      if(kind===1)continue
      const [u,v]=point(j)
      if(!grid.free((x+u)/2,(y+v)/2)||touchesBoundary(x,y,u,v))continue
      const weight=(kind===3?1:unpavedCost)+(state(i)===3?1:unpavedCost)
      const nextCost=cost+.5*resolution*weight
      if(parent[j]!==-1 && costs[j]<=nextCost)continue
      parent[j]=i
      costs[j]=nextCost
      queue.push({i:j,cost:nextCost,priority:nextCost+heuristic([u,v])})
    }
  }
  return {xy:null,visited,cost:null}
}

function classify(x,y){
  let best=axisRadius,axis=null
  for(const s of nearby(x,y)){
    if(s.axis.acceso==='restringido')continue
    const distance=toSegment([x,y],s)
    if(distance>=best)continue
    best=distance
    axis=s.axis
  }
  return axis
}

function recordInterval(list,key,from,to,start,end){
  const last=list.at(-1)
  if(last?.tipo===key && Math.abs(last.fin-start)<1e-8){
    last.fin=end
    last.hasta=to
  }else{
    list.push({tipo:key,inicio:start,fin:end,desde:from,hasta:to})
  }
}

function verify(player,xy){
  const start={...player}
  const huecos=[],zonas=[]
  const estimados={}
  let metres=0,z=streets.height(player.x,player.y),salto=0,saltoEn=null
  for(const [x,y] of xy.slice(1)){
    while(Math.hypot(x-player.x,y-player.y)>1e-8){
      const from=[player.x,player.y],step=Math.min(.05,Math.hypot(x-player.x,y-player.y))
      const moved=walk(grid,player,Math.atan2(x-player.x,player.y-y),1,0,step)
      assert(moved>=step-1e-10 && grid.free(player.x,player.y),'Paso bloqueado por la máscara '+JSON.stringify({from,x,y,moved,step}))
      const to=[player.x,player.y]
      const nextHeight=streets.height(...to)
      const rise=Math.abs(nextHeight-z)
      if(rise>salto){
        salto=rise
        saltoEn={desde:from,hasta:to}
      }
      z=nextHeight
      if(!hasPavement(...to))recordInterval(huecos,'sin pavimento',from,to,metres,metres+moved)
      const near=classify(...to)
      const category=near?.acceso??'sin eje atribuido'
      recordInterval(zonas,category,from,to,metres,metres+moved)
      if(category==='estimado')estimados[near.id]=(estimados[near.id]??0)+moved
      metres+=moved
    }
  }
  // Ejecutar también la comprobación común con el control original de colisiones.
  const result=run(start,xy,true)
  assert(result?.choques===0 && result.exterior===0 && Math.abs(result.metros-metres)<1e-6)
  assert(Math.abs(result.salto-salto)<1e-10)
  const totalByAccess=Object.fromEntries(['peatonal','estimado','sin eje atribuido'].map(access=>
    [access,zonas.filter(z=>z.tipo===access).reduce((sum,z)=>sum+z.fin-z.inicio,0)]))
  assert(Math.abs(Object.values(totalByAccess).reduce((sum,m)=>sum+m,0)-metres)<1e-6)
  const sumHoles=huecos.reduce((sum,z)=>sum+z.fin-z.inicio,0)
  assert(Math.abs(sumHoles-result.fuera)<1e-6)
  return {...result,saltoEn,huecos,zonas,porAcceso:totalByAccess,estimados}
}

const results=targets.map(({lot:id,name:nombre,walk:[x,y]})=>{
  const destino=[x,y],{xy,visited,cost}=find(destino)
  const record={id,nombre,destino,xy,celdasVisitadas:visited,coste:cost,exclusion,axisRadius,ida:null,vuelta:null}
  assert(xy,id)
  const ejeRestringidoMasCercano=nearestRestricted(xy)
  assert(ejeRestringidoMasCercano.metros>=exclusion,id)
  const player={x:origen[0],y:origen[1]}
  const ida=verify(player,xy)
  assert(dist([player.x,player.y],destino)<1e-8)
  const vuelta=verify(player,xy.toReversed())
  assert(dist([player.x,player.y],origen)<1e-8)
  return {...record,ida,vuelta,ejeRestringidoMasCercano}
})
writeFileSync(file(allLots?'explora/pruebas/pavimento-b01.json':'explora/pruebas/norte-b01.json'),JSON.stringify(results,null,2)+'\n')
console.table(results.map(({id,celdasVisitadas,ida,vuelta,ejeRestringidoMasCercano})=>({
  id,celdasVisitadas,idaMetros:ida?.metros,vueltaMetros:vuelta?.metros,
  fueraIda:ida?.fuera,fueraVuelta:vuelta?.fuera,estimadosIda:ida?.porAcceso.estimado,
  restringido:ejeRestringidoMasCercano?.metros,salto:ida&&Math.max(ida.salto,vuelta.salto)
})))
