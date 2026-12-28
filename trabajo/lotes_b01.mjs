import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {dist, file, inside, json, lineIsClear, network, origen, project, run, streets} from './accesos_b01.mjs'

const maximumLink=15
const extendedLink={id:'B01-T1911',maximum:20}
const points=json('explora/datos/puntos.json').filter(p=>p.lot.startsWith('B01-'))
const lotIds=json('atlas/datos/lotes.geojson').features.filter(f=>f.properties.zona==='B01')
  .map(f=>f.properties.id).sort()
assert.equal(lotIds.length,13)
assert.deepEqual(points.map(p=>p.lot).sort(),lotIds)

const {edges,paths}=network({requireRoundTrip:true,limitToB01:true})
const edgesById=new Map(edges.map(edge=>[edge.id,edge]))
const inventory=json('explora/pruebas/tramos-b01.json')
const pathLength=xy=>xy.slice(1).reduce((sum,p,i)=>sum+dist(p,xy[i]),0)
const uniquePoints=line=>line.filter((p,i)=>!i || dist(p,line[i-1])>1e-8)

function nearestTo(point,lines){
  let nearest=null
  for(const {id,xy,acceso} of lines){
    for(let i=1;i<xy.length;i++){
      const projection=project(point,xy[i-1],xy[i]),metres=dist(point,projection)
      if(!nearest || metres<nearest.metros)nearest={id,metros:metres,xy:projection,acceso}
    }
  }
  return nearest
}

function routeTo({lot:id,name:nombre,walk:[x,y]}){
  const destino=[x,y]
  const base={id,nombre,destino,xy:null,ida:null,vuelta:null}
  if(!inside(x,y))return {...base,estado:'Llegada fuera de B01'}
  if(!streets.free(x,y))return {...base,estado:'Llegada ocupada'}

  const limit=id===extendedLink.id?extendedLink.maximum:maximumLink
  const candidates=[]
  let nearest=null
  for(const edge of edges){
    if(!paths.has(String(edge.xy[0])) && !paths.has(String(edge.xy.at(-1))))continue
    for(let i=1;i<edge.xy.length;i++){
      const start=edge.xy[i-1],end=edge.xy[i]
      const q=project(destino,start,end),gap=dist(q,destino)
      if(!nearest || gap<nearest.metros)nearest={id:edge.id,metros:gap,xy:q}
      if(gap>limit)continue
      // Si falla la perpendicular, probar otras posiciones sobre el mismo eje.
      const samples=[q]
      const count=Math.ceil(dist(start,end)/.5)
      for(let j=0;j<=count;j++)samples.push(start.map((v,k)=>v+(end[k]-v)*j/count))
      for(const point of samples){
        const link=dist(point,destino)
        if(link>limit || !lineIsClear([point,destino],true))continue
        const tails=[edge.xy.slice(0,i),edge.xy.slice(i).reverse()]
        for(const tail of tails){
          const path=paths.get(String(tail[0]))
          if(!path)continue
          const line=uniquePoints(path.line.concat(tail.slice(1),[point,destino]))
          const used=pathLength([...tail,point])>1e-8?[...path.ids,edge.id]:path.ids
          candidates.push({line,link,metres:pathLength(line),eje:edge.id,ids:[...new Set(used)]})
        }
      }
    }
  }
  const diagnostic=()=>({
    ejeConectadoMasCercano:nearest,
    ejeNoRestringidoMasCercano:nearestTo(destino,inventory.filter(t=>t.acceso!=='restringido')),
    ejeRestringidoMasCercano:nearestTo(destino,inventory.filter(t=>t.acceso==='restringido'))
  })
  for(const {line,link,eje,ids} of candidates.sort((a,b)=>a.link-b.link || a.metres-b.metres)){
    const p={x:origen[0],y:origen[1]}
    const ida=run(p,line,true)
    if(ida?.choques!==0 || dist([p.x,p.y],destino)>1e-8)continue
    const vuelta=run(p,line.toReversed(),true)
    if(vuelta?.choques!==0 || dist([p.x,p.y],origen)>1e-8)continue
    assert.equal(ida.exterior+vuelta.exterior,0,id)
    assert(Math.abs(ida.metros-vuelta.metros)<1e-6,id)
    const expanded=link>maximumLink
    return {...base,estado:expanded?'Enlace ampliado':'Conectada',xy:line,ida,vuelta,eje,enlace:link,tramos:ids,
      estimados:ids.filter(key=>edgesById.get(key).access==='estimado'),
      desvios:ids.filter(key=>edgesById.get(key).detour),...(expanded?diagnostic():{})}
  }
  return {...base,estado:'Sin enlace probado',...diagnostic()}
}

const routes=points.map(routeTo)
writeFileSync(file('explora/pruebas/itinerarios-b01.json'),JSON.stringify(routes,null,2)+'\n')
console.table(routes.map(({id,estado,ida,enlace,estimados,ejeConectadoMasCercano})=>({
  id,estado,metros:ida?.metros.toFixed(3),enlace:enlace?.toFixed(3),
  estimados:estimados?.length,distancia:ejeConectadoMasCercano?.metros.toFixed(3)
})))
