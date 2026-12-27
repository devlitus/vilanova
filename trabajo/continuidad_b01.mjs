import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {Streets} from '../explora/src/rutas.js'
import {walk} from '../app/proyecto/src/ciudad.js'

const path=name=>new URL('../explora/pruebas/'+name,import.meta.url)
const read=name=>readFileSync(path(name),'utf8').replace(/^\uFEFF/,'')
function rows(name){
  const [header,...lines]=read(name+'-b01.csv').trimEnd().split(/\r?\n/)
  const names=header.split(';')
  return lines.map(line=>{
    const values=line.split(';')
    assert.equal(values.length,names.length)
    return Object.fromEntries(names.map((k,i)=>[k,values[i]]))
  })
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

const nodes=new Map(rows('nodos').map(n=>[n.ID,[+n.X,+n.Y]]))
const lines=new Map(JSON.parse(read('tramos-b01.json')).filter(t=>t.acceso!=='restringido').map(t=>[t.id,t.xy]))
for(const t of JSON.parse(read('alternativas-b01.json'))){
  if(t.tipo==='Desvío' && lines.has(t.id))lines.set(t.id,t.xy)
}
function from(start,id){
  const pts=lines.get(id)
  assert(pts,id)
  if(pts[0].every((v,i)=>v===start[i]))return pts
  assert.deepEqual(pts.at(-1),start)
  return pts.toReversed()
}
function run(line){
  const p={x:line[0][0],y:line[0][1]}
  assert(streets.free(p.x,p.y))
  let steps=0,metres=0,jump=0,z=streets.height(p.x,p.y)
  for(const [x,y] of line.slice(1)){
    while(Math.hypot(x-p.x,y-p.y)>1e-8){
      const step=Math.min(.05,Math.hypot(x-p.x,y-p.y))
      const moved=walk(streets,p,Math.atan2(x-p.x,p.y-y),1,0,step)
      assert(moved>=step-1e-10 && streets.free(p.x,p.y))
      steps++
      metres+=moved
      const next=streets.height(p.x,p.y)
      assert(Number.isFinite(next))
      jump=Math.max(jump,Math.abs(z-next))
      z=next
    }
  }
  return {steps,metres,jump}
}
const results=[]
function test(type,id,line){
  const a=run(line),b=run(line.toReversed())
  assert(Math.abs(a.metres-b.metres)<1e-6)
  results.push({type,id,a,b,xy:line})
}
for(const row of rows('limites').filter(n=>n.Estado==='enlace candidato')){
  const ids=row.Tramos.split(',')
  assert.equal(ids.length,2)
  const [a,b]=ids.map(id=>from(nodes.get(row.ID),id))
  test('límite',row.ID,a.toReversed().concat(b.slice(1)))
}
for(const name of ['restricciones','rodeos-cadenas']){
  for(const row of rows(name).filter(r=>r.Estado==='candidata')){
    const line=[nodes.get(row.Origen)]
    for(const id of row.Ruta.split(','))line.push(...from(line.at(-1),id).slice(1))
    assert.deepEqual(line.at(-1),nodes.get(row.Destino))
    test(name,row.Tramos,line)
    assert(Math.abs(+row.Metros-results.at(-1).a.metres)<.00051)
  }
}
assert.equal(results.length,74)
writeFileSync(path('continuidad-b01.json'),JSON.stringify(results,null,2))
for(const type of new Set(results.map(r=>r.type))){
  const cases=results.filter(r=>r.type===type)
  console.log(type,cases.length,cases.reduce((s,r)=>s+r.a.metres+r.b.metres,0),Math.max(...cases.flatMap(r=>[r.a.jump,r.b.jump])))
}
