/** Contrasta los mismos destinos del ensayo revisado. No recompila Explora. */
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {chromium} from 'playwright-core'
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

// Exponer en memoria solo las dos funciones del paquete necesarias para reproducir la marcha.
const bundle=readFileSync(file('explora/juego.js'),'utf8')
const sha256=createHash('sha256').update(bundle).digest('hex')
const unique=pattern=>{
  const matches=[...bundle.matchAll(pattern)]
  assert.equal(matches.length,1,'Revisar la sonda de Explora')
  return matches[0]
}
const [anchor]=unique(/let [\w$]+=location\.hash\.slice\(1\)/g)
const [,walk,grid]=unique(/([\w$]+)\(([\w$]+),([\w$]+),\3\.yaw,\3\.fwd,\3\.side,[\w$]+\*\(\3\.run\?5\.8:2\)\)/g)
const probe=bundle.replace(anchor,()=>'window.paseo={walk:'+walk+',streets:'+grid+'};'+anchor)
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
try{
  const page=await browser.newPage()
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('requestfailed',r=>errors.push(r.url()))
  await page.route('**/*',r=>{
    const url=new URL(r.request().url()),name=url.pathname.slice(1)
    if(url.origin!=='http://127.0.0.1' || !/^(?:Explorar\.html|juego\.js|src\/style\.css|datos\/[\w-]+\.(?:png|js|jpg))$/.test(name))
      return r.abort()
    if(name==='juego.js')return r.fulfill({contentType:'text/javascript',body:probe})
    return r.fulfill({path:fileURLToPath(file('explora/'+name))})
  })
  await page.goto('http://127.0.0.1/Explorar.html')
  await page.waitForFunction(()=>window.paseo && document.querySelector('#hud')?.hidden===false)
  const cases=[...original.map(r=>({ref:r.ref,xy:r.ida,...r.prueba})),...paths]
  const chrome=await page.evaluate(routes=>{
    const {walk,streets}=window.paseo
    return routes.map(({ref,xy})=>{
      const p={x:xy[0][0],y:xy[0][1]}
      function test(line){
        let pasos=0,metros=0,fuera=0,salto=0,z=streets.height(p.x,p.y)
        for(const [x,y] of line.slice(1)){
          while(Math.hypot(x-p.x,y-p.y)>1e-8){
            const step=Math.min(.05,Math.hypot(x-p.x,y-p.y))
            const moved=walk(streets,p,Math.atan2(x-p.x,p.y-y),1,0,step)
            const next=streets.height(p.x,p.y)
            if(++pasos>100000 || !streets.free(p.x,p.y) || moved<step-1e-10 || !Number.isFinite(next))
              throw Error('Marcha interrumpida '+ref)
            metros+=moved
            salto=Math.max(salto,Math.abs(next-z))
            z=next
            if(!streets.pav[(1000+Math.round(p.y*4))*3601+2400+Math.round(p.x*4)])fuera+=moved
          }
        }
        return {pasos,metros,fuera,salto,fin:[p.x,p.y]}
      }
      return {ref,ida:test(xy),vuelta:test(xy.toReversed())}
    })
  },cases.map(({ref,xy})=>({ref,xy})))
  assert.deepEqual(errors,[])
  assert.equal(chrome.length,cases.length)
  for(const [i,t] of chrome.entries()){
    const r=cases[i]
    assert.equal(t.ref,r.ref)
    for(const s of ['ida','vuelta']){
      assert.equal(t[s].pasos,r[s].pasos)
      assert(dist(t[s].fin,r.xy.at(s==='ida'?-1:0))<1e-8)
      for(const k of ['metros','fuera','salto'])assert(Math.abs(t[s][k]-r[s][k])<1e-6,r.ref+' '+s+' '+k)
    }
  }
  const result={sha256,version:browser.version(),antes,despues,paths,chrome}
  writeFileSync(file('explora/pruebas/desvios-patrimonio-b01.json'),JSON.stringify(result,null,2)+'\n')
  console.log('Chrome',result.version,sha256,chrome.length*2,'trayectos')
}finally{await browser.close()}
