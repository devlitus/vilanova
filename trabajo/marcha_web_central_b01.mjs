// Ejecutar con los registros de marcha de escritorio y de Explora ya generados.
import assert from 'node:assert/strict'
import {readFileSync, writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {Streets, walk} from '../app/proyecto/src/ciudad.js'

const file = name => new URL('../'+name, import.meta.url)
const local = name => file('explora/pruebas/'+name+'-b01')
const read = (name, ext) => readFileSync(new URL(local(name).href+ext),'utf8').replace(/^\uFEFF/,'')
const json = name => JSON.parse(read(name,'.json'))
function rows(name) {
  const [header,...lines] = read(name,'.csv').trimEnd().split(/\r?\n/)
  const fields = header.split(';')
  return lines.map(line=>{
    const values = line.split(';')
    assert.equal(values.length,fields.length,name)
    return Object.fromEntries(fields.map((f,i)=>[f,values[i]]))
  })
}
function index(records, key) {
  const map = new Map(records.map(row=>[key(row),row]))
  assert.equal(map.size,records.length)
  return map
}
function csv(name, list) {
  const fields=Object.keys(list[0])
  const text=[fields.join(';'),...list.map(row=>fields.map(k=>row[k]).join(';'))]
  writeFileSync(new URL(local(name).href+'.csv'),'\uFEFF'+text.join('\n')+'\n')
}
function tally(items) {
  const counts={}
  for (const s of items) counts[s]=(counts[s]??0)+1
  return counts
}

const bytes=readFileSync(file('app/proyecto/modelos/paso.bin'))
assert(bytes.equals(readFileSync(file('trabajo/walk.bin'))))
const html=readFileSync(file('app/Vilanova.html'),'utf8')
const packed=html.match(/window\.assets=\["([a-zA-Z0-9+/=]+)"/)
assert(packed && bytes.equals(gunzipSync(Buffer.from(packed[1],'base64'))),'Mapa central del HTML')
const streets=new Streets(bytes)
const axes=json('tramos')
const axisById=index(axes,t=>t.id)
const desktop=index(rows('marcha-escritorio'),r=>[r.Tramo,r.Prueba,r.Sentido].join('/'))
const explore=index(rows('marcha-tramos'),r=>[r.Tramo,r.Prueba,r.Sentido].join('/'))
const profiles=index(rows('perfiles-tramos'),r=>r.Tramo)
const desktopPaths=index(json('desvios-escritorio'),r=>r.id)
const explorePaths=index(json('alternativas'),r=>r.id)
const senses=['Ida','Vuelta']
assert.equal(axisById.size,702)
assert.equal(profiles.size,702)
assert.equal(desktopPaths.size,12)
assert.equal(explorePaths.size,25)
for(const map of [desktopPaths,explorePaths])for(const id of map.keys())assert(axisById.has(id))
function compareSource(map,axis,kind,sense) {
  const key=[axis.id,kind,sense].join('/')
  const r=map.get(key)
  assert(r && r.Acceso===axis.acceso,key)
  map.delete(key)
  return r
}

function simulate(xy,grid=streets,parts=1) {
  const p={x:xy[0][0],y:xy[0][1]}
  const out={Estado:'Directo',Pasos:0,Colisiones:0,Metros:0,Error_m:0,Xchoque:'',Ychoque:''}
  function finish(state) {
    out.Estado=state
    out.Metros=+out.Metros.toFixed(6)
    out.Error_m=Math.hypot(p.x-xy.at(-1)[0],p.y-xy.at(-1)[1])
    return out
  }
  if(!grid.free(p.x,p.y))return finish('Origen ocupado')
  for(const [x,y] of xy.slice(1)) {
    let remaining=Math.hypot(x-p.x,y-p.y)
    while(remaining>1e-8) {
      const step=Math.min(remaining,.045)
      const before={...p}
      const yaw=Math.atan2(x-p.x,p.y-y)
      for(let j=0;j<parts;j++)walk(grid,p,yaw,1,0,step/parts)
      const moved=Math.hypot(p.x-before.x,p.y-before.y)
      assert(moved<=step+1e-10 && grid.free(p.x,p.y))
      out.Pasos++
      out.Metros+=moved
      if(moved<step-1e-10) {
        if(!out.Colisiones){out.Xchoque=before.x;out.Ychoque=before.y}
        out.Colisiones++
      }
      const next=Math.hypot(x-p.x,y-p.y)
      if(moved<1e-10 || next>=remaining)return finish('Bloqueado')
      remaining=next
    }
  }
  return finish(out.Colisiones?'Deslizamiento':'Directo')
}

const attempts=[],comparison=[]
for(const t of axes) {
  const id=t.id, profile=profiles.get(id)
  assert(profile && profile.Lote===t.lote && profile.Acceso===t.acceso,id)
  const desk=senses.map(s=>compareSource(desktop,t,'Eje',s))
  const exp=senses.map(s=>compareSource(explore,t,'Eje',s))
  const {Recorte:clip,Resultado:result}=desk[0]
  assert(desk.every(r=>r.Recorte===clip && r.Resultado===result))
  assert.equal(desktopPaths.has(id),result==='Desvío')
  assert.equal(explorePaths.has(id),['Desvío','Aproximación'].includes(profile.Resultado))
  for(const [i,s] of senses.entries()){
    assert.equal(exp[i].Estado,profile[s])
    if(desktopPaths.has(id))assert.equal(compareSource(desktop,t,'Desvío',s).Estado,'Directo')
    if(explorePaths.has(id))assert.equal(compareSource(explore,t,profile.Resultado,s).Estado,'Directo')
  }
  const record={Tramo:id,Lote:t.lote,Acceso:t.acceso,Recorte:clip,
    Escritorio:result,EscritorioIda:desk[0].Estado,EscritorioVuelta:desk[1].Estado,
    WebCentral:clip,WebIda:'',WebVuelta:'',AlternativaWeb:'',
    Explora:profile.Resultado,ExploraIda:exp[0].Estado,ExploraVuelta:exp[1].Estado}
  comparison.push(record)
  if(clip!=='Dentro') {
    assert(['Parcial','Fuera'].includes(clip))
    record.EscritorioIda=record.EscritorioVuelta=''
    continue
  }
  assert(t.xy.every(([x,y])=>Math.max(Math.abs(x),Math.abs(y))<248))
  function trial(kind,xy) {
    assert.deepEqual(xy[0],t.xy[0])
    assert.deepEqual(xy.at(-1),t.xy.at(-1))
    return senses.map((s,i)=>{
      const test={Tramo:id,Acceso:t.acceso,Prueba:kind,Sentido:s,...simulate(i?xy.toReversed():xy)}
      attempts.push(test)
      return test.Estado
    })
  }
  const pair=trial('Eje',t.xy)
  record.WebIda=pair[0]
  record.WebVuelta=pair[1]
  if(pair.every(s=>s==='Directo')) record.WebCentral='Directo'
  else if(pair.includes('Origen ocupado'))record.WebCentral='Extremo ocupado'
  else {
    record.WebCentral='Sin desvío limpio'
    const options=[['Escritorio',desktopPaths.get(id)],['Explora',explorePaths.get(id)]]
    for(const [name,path] of options) {
      if(!path || path.tipo==='Aproximación') continue
      if(trial('Desvío '+name,path.xy).every(s=>s==='Directo')) {
        record.WebCentral='Desvío'
        record.AlternativaWeb=name
        break
      }
    }
  }
}
assert.equal(desktop.size+explore.size,0)
const interior=comparison.filter(r=>r.Recorte==='Dentro')
assert.equal(interior.length,350)
assert.equal(comparison.filter(r=>r.Recorte==='Parcial').length,16)
assert.equal(comparison.filter(r=>r.Recorte==='Fuera').length,336)
const main=attempts.filter(t=>t.Prueba==='Eje')
assert.equal(main.length,700)
assert.deepEqual(tally(main.map(t=>t.Estado)),{Directo:668,Deslizamiento:16,Bloqueado:11,'Origen ocupado':5})
assert.equal(main.reduce((sum,t)=>sum+t.Colisiones,0),1012)
assert.equal(main.reduce((sum,t)=>sum+t.Pasos,0),295150)
assert.deepEqual(tally(attempts.filter(r=>r.Prueba!=='Eje').map(r=>r.Prueba+' '+r.Estado)),
  {'Desvío Escritorio Directo':24})
const clean=interior.filter(r=>['Directo','Desvío'].includes(r.WebCentral))
console.log('Mapa modificado',streets.data.reduce((n,x,i)=>n+(x!==bytes[i]),0))
console.log('Ejes',tally(main.map(r=>r.Estado)),'Pasos',main.reduce((n,r)=>n+r.Pasos,0),
  'Recortes',main.reduce((n,r)=>n+r.Colisiones,0))
for(const key of ['Escritorio','WebCentral','Explora'])console.log(key,tally(interior.map(r=>r[key])))
console.log('Alternativas',tally(attempts.filter(r=>r.Prueba!=='Eje').map(r=>r.Prueba+' '+r.Estado)))
console.log('Acceso',tally(clean.map(r=>r.Acceso)))
for(const r of interior) {
  if(r.Escritorio!==r.WebCentral || r.WebCentral!==r.Explora ||
    r.EscritorioIda!==r.WebIda || r.EscritorioVuelta!==r.WebVuelta)
    console.log(r.Tramo,r.Escritorio,r.WebCentral,r.Explora,r.EscritorioIda,r.WebIda,r.EscritorioVuelta,r.WebVuelta)
}
// Aislar el efecto de subdividir cada paso, sin tocar la rejilla instalada.
const bare=Object.create(streets)
bare.data=bytes
const carrer=axisById.get('B01-T2110-704404980-02').xy.toReversed()
for(const grid of [streets,bare])for(const parts of [1,4]){
  const t=simulate(carrer,grid,parts)
  assert.equal(t.Estado,parts===1?'Deslizamiento':'Bloqueado')
  assert.deepEqual([t.Metros,t.Colisiones],parts===1?[53.340084,20]:[12.344859,31])
  console.log(grid===streets?'Web':'Base',parts,t.Estado,t.Metros,t.Colisiones)
}
const accepted=index(clean,r=>r.Tramo)
const successful=attempts.filter(r=>{
  const record=accepted.get(r.Tramo)
  return record && r.Prueba===(record.AlternativaWeb?'Desvío '+record.AlternativaWeb:'Eje')
})
const shared=clean.filter(r=>[r.Escritorio,r.Explora].every(s=>['Directo','Desvío'].includes(s)))
assert.equal(successful.length,692)
assert(successful.every(r=>r.Estado==='Directo' && !r.Colisiones && r.Error_m<=1e-8))
assert.equal(shared.length,344)
assert.deepEqual(tally(shared.map(r=>r.Acceso)),{peatonal:204,estimado:118,restringido:22})
const complete=s=>s==='Directo'||s==='Desvío'
assert.deepEqual(clean.filter(r=>!complete(r.Explora)).map(r=>r.Tramo).sort(),
  ['B01-T2010-704378458-01','B01-T2010-704378459-01'])
assert.deepEqual(interior.filter(r=>!complete(r.WebCentral)&&complete(r.Explora)).map(r=>r.Tramo),
  ['B01-T2011-609995121-01'])
assert.deepEqual(interior.filter(r=>!complete(r.WebCentral)&&!complete(r.Explora)).map(r=>r.Tramo).sort(),
  ['B01-T2009-699239568-01','B01-T2009-699239568-02','B01-T2009-699239568-03'])
assert(interior.every(r=>r.EscritorioIda===r.WebIda))
assert.equal(accepted.size,346)
assert.deepEqual(interior.filter(r=>r.EscritorioIda!==r.WebIda || r.EscritorioVuelta!==r.WebVuelta)
  .map(r=>r.Tramo),['B01-T2110-704404980-02'])
assert(interior.every(r=>r.Escritorio===r.WebCentral))
console.log('Comunes',shared.length,tally(shared.map(r=>r.Acceso)))
console.log('Metros limpios',successful.reduce((n,r)=>n+r.Metros,0))
csv('marcha-web-central',attempts)
csv('comparativa-marcha',comparison)
