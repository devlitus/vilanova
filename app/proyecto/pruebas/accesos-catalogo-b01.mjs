/** Ida y vuelta desde la Vila hasta cinco paradas exteriores del catálogo. */
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {readFileSync,writeFileSync} from 'node:fs'
import {verificarMarcha} from './verificar-marcha-b01.mjs'
import {dist,file,json,origen,project,run,streets} from '../../../trabajo/accesos_b01.mjs'
import {routeB01} from '../../../trabajo/guia_interior_b01.mjs'

const proof='explora/pruebas/'
const point=([x,y])=>({x,y})
const coordinates=({x,y})=>[x,y]
const index=(x,y)=>(1000+Math.round(y*4))*3601+2400+Math.round(x*4)
const python=(command,input)=>JSON.parse(execFileSync('python',['-B','trabajo/accesos_catalogo_b01.py',command],
  {cwd:file('./'),input:JSON.stringify(input),encoding:'utf8'}))

const restricted=json(proof+'tramos-b01.json').filter(t=>t.acceso==='restringido')
const barriers=readFileSync(file(proof+'nodos-b01.csv'),'utf8').trim().split(/\r?\n/).slice(1)
  .map(line=>line.split(';')).filter(row=>row[6]).map(row=>[+row[3],+row[4]])
assert.equal(restricted.length,34)
assert.equal(barriers.length,2)

// La semidiagonal garantiza que se excluya toda celda que toque la banda de 1 m.
const margin=1+Math.SQRT2/8
const blocked=new Set()
function block(a,b){
  for(let i=Math.ceil(4*(Math.min(a[0],b[0])-margin));i<=4*(Math.max(a[0],b[0])+margin);i++){
    for(let j=Math.ceil(4*(Math.min(a[1],b[1])-margin));j<=4*(Math.max(a[1],b[1])+margin);j++){
      const p=[i/4,j/4]
      if(dist(p,project(p,a,b))<=margin)blocked.add(index(...p))
    }
  }
}
for(const {xy} of restricted)xy.slice(1).forEach((p,i)=>block(xy[i],p))
for(const p of barriers)block(p,p)
const paved={free:(x,y)=>y>=-250 && streets.free(x,y) && !blocked.has(index(x,y)) &&
  (streets.pav[index(x,y)] || dist([x,y],origen)<=1)}

const results=python('puntos').map(r=>{
  const path=routeB01(paved,point(origen),point(r.parada))
  assert(path,'Sin ruta por la capa viaria para '+r.ref)
  const xy=path.corners.map(coordinates)
  const player=point(origen)
  const ida=run(player,xy,true)
  assert(ida && dist(coordinates(player),r.parada)<1e-8,r.ref)
  const vuelta=run(player,xy.toReversed(),true)
  assert(vuelta && dist(coordinates(player),origen)<1e-8,r.ref)
  assert.equal(ida.choques+vuelta.choques+ida.exterior+vuelta.exterior,0,r.ref)
  return {...r,xy,ida,vuelta,separacionFrente:dist(r.parada,r.frente)}
})

const checks=python('verificar',results)
for(const r of results)Object.assign(r,checks[r.ref])
const browser=await verificarMarcha(results)
writeFileSync(file(proof+'accesos-catalogo-b01.json'),JSON.stringify({results,...browser},null,2)+'\n')
console.table(results.map(r=>({ficha:r.ref,frente:r.separacionFrente,
  metros:r.ida.metros,fuera:r.ida.fuera+r.vuelta.fuera,restriccion:r.margenRestricciones,
  bolardo:r.margenBolardos,perimetro:r.margenPerimetro})))
