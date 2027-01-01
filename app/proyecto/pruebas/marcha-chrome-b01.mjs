/** Regresión local de Explora. No edita los archivos de la entrega.
 * Ejecutar con node app/proyecto/pruebas/marcha-chrome-b01.mjs
 * --vila captura el Ayuntamiento. --observacion incorpora las vistas de vistas_b01.mjs.
 * --oblicuas usa las seis perspectivas de vistas_b01.mjs --oblicuas.
 * --continuidad contrasta enlaces y rodeos generados por continuidad_b01.mjs.
 * --diana recorre el rodeo ampliado de diana_b01.py entre ambas bocas.
 * --circuitos comprueba cada componente sin reiniciar al cambiar de tramo.
 * --pont exige los seis cambios del Pont del Nin y comprueba las dos bocas.
 * EXPLORA_JUEGO_B01 permite probar una copia autónoma contra los controles originales.
 * --bolardos verifica los dos laterales de Lleida y el cambio de lote.
 * --desvios comprueba los rodeos de Recreo y Sant Gervasi desde los extremos del eje.
 * --santa compara el desvío de Santa Eulàlia con un inicio 1 cm hacia el interior.
 * --rodeo prueba la alternativa de rodeo_sant_antoni_b01.mjs al Pont del Nin.
 * --portales verifica las cinco aproximaciones de aproximaciones_portales_b01.mjs.
 * --acera verifica el aviso de llegada a T2008 antes del tramo residencial.
 * --sur recorre la alternativa corregida de T2008 desde la Vila y vuelve.
 * --pavimento comprueba los 13 recorridos de norte_b01.mjs --todos.
 * --lotes reproduce las once rutas de ejes y los dos trazados de norte_b01.mjs.
 * --guia compara el planificador general anterior con guia_lotes_b01.mjs.
 * --interior pulsa los 13 botones y comprueba la guía integrada. --candidata usa el paquete previo a instalar.
 * Para reproducir las rutas del patrimonio añadir --patrimonio.
 */
import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {resolve,sep} from 'node:path'
import {createHash} from 'node:crypto'

const original=new URL('../../../explora/',import.meta.url)
const pont=process.argv.includes('--pont')
const copy=process.env.EXPLORA_JUEGO_B01
const base=copy?pathToFileURL(resolve(copy)+sep):original
const path=name=>fileURLToPath(new URL(name,base))
const read=name=>readFileSync(new URL(name,name.startsWith('pruebas/')?original:base),'utf8').replace(/^\uFEFF/,'')
const json=name=>JSON.parse(read('pruebas/'+name+'-b01.json'))
const dir=pont&&base.href===original.href?'pruebas/chrome-pont-b01/':'pruebas/chrome-b01/'
mkdirSync(path(dir),{recursive:true})
const bundle=read(process.argv.includes('--candidata')?'pruebas/guia-candidata.js':'juego.js')
const sha256=createHash('sha256').update(bundle).digest('hex')
// El empaquetador puede renombrar las variables cuando se recompila el juego.
function match(pattern){
  const matches=[...bundle.matchAll(pattern)]
  assert.equal(matches.length,1,'Revisar el punto de instrumentación '+pattern)
  return matches[0]
}
const [anchor]=match(/let [\w$]+=location\.hash\.slice\(1\)/g)
const [frame,dt]=match(/requestAnimationFrame\([\w$]+\);let ([\w$]+)=Math\.min\(\.09,\([\w$]+-[\w$]+\)\/1e3\);/g)
const [,walk,grid,player]=match(/([\w$]+)\(([\w$]+),([\w$]+),\3\.yaw,\3\.fwd,\3\.side,[\w$]+\*\(\3\.run\?5\.8:2\)\)/g)
const [,locate]=match(/function ([\w$]+)\(\)\{let [\w$]+=17;[^{}]*for\(let [\w$]+ of [\w$]+\)if\([\w$]+\.walk\)/g)
const [,dirty,snap]=match(/\.mini\(\),([\w$]+)=([\w$]+)=!1\}await /g)
const [,route]=match(/,?!([\w$]+)\)\{[\w$]+\("Sin paso desde este punto/g)
// La sonda se añade solo a la respuesta de prueba.
const exposed='window.probe={streets:'+grid+',player:'+player+',walk:'+walk+',locate:'+locate+
  ',route:()=>'+route+',redraw:()=>{'+dirty+'='+snap+'=true}};'
const probe=bundle.replace(anchor,()=>exposed+anchor)
 .replace(frame,()=>frame+'if(window.tickB01)'+dt+'=window.tickB01();')
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
try {
 const page=await browser.newPage({viewport:{width:960,height:540}})
 const errors=[]
 const packages={}
 page.on('pageerror',e=>errors.push(e.message))
 page.on('requestfailed',r=>errors.push(r.url()))
 // Origen ficticio. Playwright resuelve todas las peticiones en memoria.
 await page.route('**/*',async r=>{
   const url=new URL(r.request().url()), name=url.pathname.slice(1)
   if(url.origin!=='http://127.0.0.1' || !/^(?:Explorar\.html|juego\.js|src\/style\.css|datos\/[\w-]+\.(?:png|js|jpg))$/.test(name))
     return r.abort()
   if(name==='juego.js')return r.fulfill({contentType:'text/javascript',body:probe})
   if(/^datos\/(base|barrio)(-web-b01)?\.js$/.test(name)){
     const body=readFileSync(path(name))
     packages[name]=createHash('sha256').update(body).digest('hex')
     return r.fulfill({contentType:'text/javascript',body})
   }
   return r.fulfill({path:path(name)})
 })
 await page.goto('http://127.0.0.1/Explorar.html')
 await page.waitForFunction(()=>window.probe && document.querySelector('#hud')?.hidden===false)
 if(pont)assert.deepEqual(Object.keys(packages).sort(),['datos/barrio-web-b01.js','datos/base-web-b01.js'])
 const tramos=json('tramos'),alts=json('alternativas')
 const cases=[...tramos.map(r=>({...r,tipo:'Eje'})),...alts]
 const tests=await page.evaluate(routes=>{
   const {walk,streets}=window.probe
   function test({id,tipo,xy},reverse,player){
     const line=reverse?xy.toReversed():xy
     const p=player??{x:line[0][0],y:line[0][1]}
     if(Math.hypot(p.x-line[0][0],p.y-line[0][1])>1e-8)throw Error('Discontinuidad '+id)
     let steps=0,hits=0,metres=0,jump=0
     const finish=state=>({id,tipo,sense:reverse?'Vuelta':'Ida',state,steps,hits,metres,jump})
     if(!streets.free(p.x,p.y))return finish('Origen ocupado')
     let z=streets.height(p.x,p.y)
     for(const [x,y] of line.slice(1)){
       while(Math.hypot(x-p.x,y-p.y)>1e-8){
         const step=Math.min(.05,Math.hypot(x-p.x,y-p.y))
         const moved=walk(streets,p,Math.atan2(x-p.x,p.y-y),1,0,step)
         if(++steps>100000 || !streets.free(p.x,p.y))throw Error(id)
         const next=streets.height(p.x,p.y)
         if(!Number.isFinite(next))throw Error('Cota '+id)
         jump=Math.max(jump,Math.abs(next-z));z=next
         metres+=moved
         if(moved<step-1e-10)hits++
         if(moved<1e-10)return finish('Bloqueado')
       }
     }
     return finish(hits?'Deslizamiento':'Directo')
   }
   window.runB01=test
   return routes.flatMap(r=>[test(r,false),test(r,true)])
 },cases)
 const reference=read('pruebas/marcha-tramos-b01.csv').trimEnd().split(/\r?\n/).slice(1).map(l=>l.split(';'))
 assert.equal(tramos.length,702)
 assert.equal(reference.length,1454)
 assert.equal(tests.length,reference.length)
 const key=parts=>JSON.stringify(parts)
 const index=new Map(reference.map(r=>[key([r[0],r[5],r[4]]),r]))
 assert.equal(index.size,tests.length)
 const changes=tests.filter(t=>{
   const id=key([t.id,t.tipo,t.sense])
   const r=index.get(id)
   assert(index.delete(id),id)
   assert.deepEqual([t.id,t.tipo,t.sense],[r[0],r[5],r[4]])
   return t.state!==r[6] || t.steps!==+r[10] || t.hits!==+r[11] || Math.abs(t.metres-r[12])>1e-6 || Math.abs(t.jump-r[19])>1e-6
 })
 const save=(file,data)=>writeFileSync(path(dir+file+'.json'),JSON.stringify({sha256,packages,chrome:browser.version(),...data},null,2))
 save('comparacion',{tests,changes})
 console.log('Pruebas',tests.length,'diferencias',changes.length,changes.slice(0,2))
 if(pont){
   const ids=['151043682-02','802728494-01','802728495-01'].map(id=>'B01-T2011-'+id)
   const expected=ids.flatMap(id=>['Ida','Vuelta'].map(sense=>key([id,'Eje',sense])))
   assert.deepEqual(changes.map(t=>key([t.id,t.tipo,t.sense])).sort(),expected.sort())
   for(const t of changes){
     const {xy}=tramos.find(r=>r.id===t.id)
     const lengths=xy.slice(1).map(([x,y],i)=>Math.hypot(x-xy[i][0],y-xy[i][1]))
     assert.equal(t.state,'Directo')
     assert.equal(t.hits,0)
     assert.equal(t.steps,lengths.reduce((n,d)=>n+Math.ceil(d/.05),0))
     assert(Math.abs(t.metres-lengths.reduce((a,b)=>a+b))<1e-8 && t.jump<.0024)
   }
 }else assert.equal(changes.length,0)
 if(process.argv.includes('--circuitos')){
   const {circuits}=await import('./circuitos-b01.mjs')
   function table(name){
     const [header,...lines]=read('pruebas/'+name+'-b01.csv').trimEnd().split(/\r?\n/)
     const cols=header.split(';')
     return lines.map(l=>Object.fromEntries(l.split(';').map((v,i)=>[cols[i],v])))
   }
   const data=circuits(tramos,alts,table('perfiles-tramos'),table('nodos'),{pont})
   const summaries=await page.evaluate(({groups,edges})=>{
     const lookup=new Map(edges.map(t=>[t.id,t]))
     return groups.map(({steps,lots,estimated})=>{
       const p={},runs=[]
       let start
       for(const {id,reverse} of steps){
         const t=lookup.get(id)
         if(!start){
           start=t.xy.at(reverse?-1:0)
           ;[p.x,p.y]=start
         }
         const result=window.runB01(t,reverse,p)
         if(result.state!=='Directo')throw Error(id+' '+result.state)
         runs.push(result)
       }
       return {lots,estimated,start,count:runs.length/2,metres:runs.reduce((a,r)=>a+r.metres,0),
         jump:Math.max(...runs.map(r=>r.jump)),error:Math.hypot(p.x-start[0],p.y-start[1]),runs}
     })
   },data)
   const runs=summaries.flatMap(r=>r.runs)
   assert(summaries.every(r=>r.error<1e-8))
   assert.equal(new Set(runs.map(r=>r.id+'|'+r.sense)).size,pont?1332:1326)
   save('circuitos',{summaries,excluded:data.excluded})
   console.log('Circuitos',summaries.length,summaries.map(r=>r.count),runs.length)
 }
 if(process.argv.includes('--guia')){
   const expected=json('guia-lotes')
   const points=JSON.parse(read('datos/puntos.json')).filter(p=>p.lot.startsWith('B01-'))
   assert.equal(points.length,13)
   const runs=await page.evaluate(points=>points.map(({lot:id,walk:[x,y]})=>{
     const player={x:-3,y:9}
     const path=window.probe.streets.route(player,{x,y})
     if(!path)throw Error('Sin ruta '+id)
     const xy=path.corners.map(p=>[p.x,p.y]),t={id,tipo:'Guía',xy}
     const ida=window.runB01(t,false,player)
     const gap=Math.hypot(player.x-x,player.y-y)
     const vuelta=window.runB01(t,true,player)
     return {id,xy,ida,gap,vuelta,error:Math.hypot(player.x+3,player.y-9)}
   }),points)
   for(const r of runs){
     const ref=expected.find(t=>t.id===r.id)
     assert.deepEqual(r.xy,ref.xy)
     assert(Math.abs(r.gap-ref.gap)<1e-8 && r.error<1e-8)
     for(const side of ['ida','vuelta']){
       const t=r[side],v=ref[side]
       assert.equal(t.hits,v.choques)
       assert.equal(t.steps,v.pasos)
       assert(Math.abs(t.metres-v.metros)<1e-6 && Math.abs(t.jump-v.salto)<1e-6)
     }
   }
   console.log('Planificador general sin corrección B01',runs.length,'con recortes',runs.filter(r=>r.ida.hits+r.vuelta.hits).length)
   save('guia-lotes',{runs})
 }
 let diana
 if(process.argv.includes('--continuidad')){
   const routes=json('continuidad')
   assert.equal(routes.length,74)
   assert.equal(new Set(routes.map(r=>r.type+'|'+r.id)).size,routes.length)
   const runs=await page.evaluate(routes=>routes.flatMap(({type,id,xy})=>
     [false,true].map(reverse=>window.runB01({tipo:type,id,xy},reverse))),routes)
   assert.equal(runs.length,148)
   for(const t of runs){
     const route=routes.find(r=>r.id===t.id && r.type===t.tipo)
     const expected=t.sense==='Ida'?route.a:route.b
     assert.equal(t.state,'Directo')
     assert.equal(t.steps,expected.steps)
     assert(Math.abs(t.metres-expected.metres)<1e-6 && Math.abs(t.jump-expected.jump)<1e-6)
   }
   diana=routes.find(r=>r.id.includes('699239568-02')).xy
   save('continuidad',{runs})
   console.log('Continuidad',runs.length,runs.reduce((n,r)=>n+r.metres,0))
 }
 const views=[]
 if(process.argv.includes('--vila'))views.push('vila')
 if(process.argv.includes('--observacion'))views.push('observacion')
 if(process.argv.includes('--oblicuas'))views.push('oblicuas')
 for(const mode of views){
   const points=mode==='oblicuas'?[]:[{id:'Vila',x:-3,y:9,yaw:.09,pitch:.23}]
   if(mode!=='vila'){
     const items=json(mode)
     const ids=mode==='oblicuas'?['A-23-1','A-23-2','A-23-3','A-23-4','A-72-1','A-72-2']:['A-23','A-47','A-68','A-72']
     assert.deepEqual(items.map(p=>p.id).sort(),ids)
     points.push(...items)
     if(mode==='observacion')points.push({id:'Ayuntamiento',...items.find(r=>r.id==='A-68').municipal})
     for(const r of items){
       assert.deepEqual(r.ida[0],[-3,9])
       assert.deepEqual(r.ida.at(-1),[r.x,r.y])
       assert.deepEqual(r.vuelta,r.ida.toReversed())
       points.push({id:r.id+'-alto',x:r.x,y:r.y,yaw:r.yaw,pitch:1.04})
     }
   }
   const result=[]
   for(const point of points){
     const record=await page.evaluate(r=>{
       const {player:p,streets,locate,redraw}=window.probe
       const {id,x,y,yaw,pitch}=r
       if(![x,y,yaw,pitch].every(Number.isFinite) || !streets.free(x,y))throw Error(id)
       const runs=[]
       if(r.ida && r.vuelta){
         for(const reverse of [false,true])runs.push(window.runB01({id,tipo:reverse?'vuelta':'ida',xy:r.ida},reverse))
       }
       Object.assign(p,{x,y,yaw,pitch,first:true,fwd:0,side:0})
       locate();redraw()
       return {id,x,y,yaw,pitch,runs}
     },point)
     await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))))
     await page.screenshot({path:path(dir+'vista-'+point.id+'.jpg'),quality:92})
     for(const run of record.runs){
       const expected=point.prueba[run.tipo]
       assert.equal(run.state,'Directo')
       assert.equal(run.steps,expected.pasos)
       assert(Math.abs(run.metres-expected.metros)<1e-6 && Math.abs(run.jump-expected.salto)<1e-6)
     }
     console.log(point.id,record.runs.map(r=>[r.state,r.metres]))
     result.push(record)
   }
   assert.deepEqual(errors,[])
   save(mode,{result})
 }
 const heritage={}
 if(process.argv.includes('--patrimonio')){
   const revised=process.argv.includes('--revisado')
   if(revised)assert(!process.argv.includes('--vistas'),'Las vistas numeradas corresponden al ensayo histórico')
   const paths=json(revised?'accesos-revisado':'accesos')
   assert.equal(paths.length,revised?49:48)
   if(revised){
     const f=paths.find(r=>r.fichas.includes('A-74'))
     assert.equal(f.ref,'3348101CF9634N')
     assert.deepEqual(f.fichas,['A-74'])
     assert.equal(f.via,'CL SANTA MADRONA')
   }
   assert.equal(new Set(paths.map(r=>r.ref)).size,paths.length)
   for(const r of paths)assert.deepEqual(r.vuelta,r.ida.toReversed())
   for(const id of ['A-51','A-54'])heritage[id]=paths.find(r=>r.fichas.includes(id)).ida
   const runs=await page.evaluate(paths=>paths.flatMap(r=>[false,true].map(reverse=>
     window.runB01({id:r.ref,tipo:'Patrimonio',xy:r.ida},reverse))),paths)
   for(const t of runs){
     const ref=paths.find(r=>r.ref===t.id).prueba[t.sense.toLowerCase()]
     assert.equal(t.state,'Directo')
     assert.equal(t.steps,ref.pasos)
     assert.equal(t.hits,ref.choques)
     assert(Math.abs(t.metres-ref.metros)<1e-6 && Math.abs(t.jump-ref.salto)<1e-6)
   }
   save(revised?'patrimonio-revisado':'patrimonio',{runs})
   if(process.argv.includes('--vistas')){
     const views=[]
     for(const [i,r] of paths.entries()){
       if(!r.frente)continue
       const view=await page.evaluate(({vuelta,frente})=>{
         const {player:p,streets,locate,redraw}=window.probe
         // Elegir un punto del camino ya ensayado, buscando 6 m de perspectiva.
         let best=null,travel=0
         for(let j=1;j<vuelta.length && travel<12;j++){
           const [a,b]=vuelta[j-1],dx=vuelta[j][0]-a,dy=vuelta[j][1]-b
           const len=Math.hypot(dx,dy)
           if(!len)continue
           for(let d=0;d<len && travel+d<=12;d+=.1){
             const x=a+dx*d/len,y=b+dy*d/len
             const u=frente.xy[0]-x,v=frente.xy[1]-y
             const distance=Math.hypot(u,v)
             if(!streets.free(x,y) || (best && Math.abs(distance-6)>=Math.abs(best.distance-6)))continue
             best={x,y,distance,yaw:Math.atan2(u,-v)}
           }
           travel+=len
         }
         if(!best)throw Error('Sin punto libre')
         Object.assign(p,{x:best.x,y:best.y,yaw:best.yaw,pitch:.16,first:true,fwd:0,side:0})
         locate();redraw()
         return best
       },r)
       await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))))
       const file='frente-'+String(i+1).padStart(2,'0')+'.jpg'
       await page.screenshot({path:path(dir+file),quality:88})
       views.push({file,fichas:r.fichas,ref:r.ref,...view})
     }
     save('vistas',{views})
     console.log('Vistas',views.length)
   }
   console.log('Patrimonio',runs.length,'directos',runs.filter(r=>r.state==='Directo').length)
 }
 const tr=id=>tramos.find(r=>r.id==='B01-T2011-'+id).xy
 const tunnel=[...tr('151043682-02'),...tr('802728494-01').slice(1),...tr('802728495-01').slice(1)]
 const samples={cotxes:json('encuentros').ensayos[0].xy,santantoni:tunnel,...heritage}
 if(diana)samples.diana=diana
 if(process.argv.includes('--diana')){
   const {xy,exterior}=json('diana').rodeo
   const runs=await page.evaluate(xy=>[false,true].map(reverse=>
     window.runB01({id:'Diana',tipo:'Exterior',xy},reverse)),xy)
   for(const t of runs){
     const ref=exterior[t.sense.toLowerCase()]
     assert.equal(t.state,'Directo')
     assert.equal(t.steps,ref.pasos)
     assert(Math.abs(t.metres-ref.metros)<1e-6 && Math.abs(t.jump-ref.salto)<1e-6)
   }
   samples['diana-bocas']=xy
   save('diana-bocas',{runs})
 }
 async function roundTrips(tipo,routes){
   const runs=await page.evaluate(({tipo,routes})=>routes.map(({id,xy})=>{
     const [x,y]=xy[0],player={x,y}
     const a=window.runB01({id,tipo,xy},false,player)
     const b=window.runB01({id,tipo,xy},true,player)
     return {id,a,b,error:Math.hypot(x-player.x,y-player.y)}
   }),{tipo,routes})
   assert.equal(new Set(runs.map(r=>r.id)).size,routes.length)
   for(const [i,r] of runs.entries()){
     assert.equal(r.id,routes[i].id)
     assert(r.error<1e-8)
     for(const side of ['a','b']){
       const t=r[side],ref=routes[i][side]
       assert.equal(t.state,'Directo')
       assert.equal(t.steps,ref.steps)
       assert(Math.abs(t.metres-ref.metres)<1e-6 && Math.abs(t.jump-ref.jump)<1e-6)
     }
   }
   console.log(tipo,runs.length,'idas y vueltas',runs.reduce((sum,r)=>sum+r.a.metres+r.b.metres,0))
   save(tipo,{runs})
 }
 if(process.argv.includes('--portales')){
   const paths=json('aproximaciones-portales')
   assert.deepEqual(paths.map(t=>t.ficha).sort(),['A-36','A-37','A-59','A-72','A-75'])
   const metrics=r=>({steps:r.pasos,metres:r.metros,jump:r.salto})
   await roundTrips('portales',paths.map(({ficha:id,xy,a,b})=>({id,xy,a:metrics(a),b:metrics(b)})))
 }
 if(process.argv.includes('--sur')){
   const r=json('sur')
   assert.equal(r.id,'B01-T2008')
   const previous=json('pavimento').find(t=>t.id===r.id)
   for(const i of [0,-1])assert.deepEqual(r.xy.at(i),previous.xy.at(i))
   await roundTrips('sur',[r])
   assert.deepEqual(r.xy.slice(-r.sur.length),r.sur)
   samples['T2008-sur']=r.sur
 }
 if(process.argv.includes('--pavimento')){
   const paths=json('pavimento')
   const goals=JSON.parse(read('datos/puntos.json')).filter(p=>p.lot.startsWith('B01-T'))
   assert.deepEqual(paths.map(t=>t.id).sort(),goals.map(t=>t.lot).sort())
   assert.equal(paths.length,13)
   const metrics=r=>({steps:r.pasos,metres:r.metros,jump:r.salto})
   await roundTrips('pavimento',paths.map(({id,xy,ida,vuelta})=>{
     assert.deepEqual(xy.at(-1),goals.find(t=>t.lot===id).walk.slice(0,2))
     return {id,xy,a:metrics(ida),b:metrics(vuelta)}
   }))
 }
 if(process.argv.includes('--rodeo')){
   const {id,xy,ida,vuelta}=json('rodeo-sant-antoni')
   assert.deepEqual(xy[0],tunnel[0])
   assert.deepEqual(xy.at(-1),tunnel.at(-1))
   const metrics=r=>({steps:r.pasos,metres:r.metros,jump:r.salto})
   await roundTrips('rodeo-sant-antoni',[{id,xy,a:metrics(ida),b:metrics(vuelta)}])
   samples[id]=xy
 }
 if(process.argv.includes('--desvios')){
   const ids=['B01-T2010-692619585-02','B01-T2011-699040635-01']
   const paths=ids.map(id=>{
     const axis=tramos.find(r=>r.id===id)
     const {xy}=alts.find(r=>r.id===id && r.tipo==='Desvío')
     assert.equal(axis.acceso,'peatonal')
     for(const i of [0,-1])assert.deepEqual(xy.at(i),axis.xy.at(i))
     function expected(sense){
       const find=tipo=>tests.find(t=>t.id===id && t.tipo===tipo && t.sense===sense)
       assert.equal(find('Eje').state,'Bloqueado')
       return find('Desvío')
     }
     return {id,xy,a:expected('Ida'),b:expected('Vuelta')}
   })
   await roundTrips('desvios',paths)
   for(const r of paths)samples[r.id]=r.xy
 }
 if(process.argv.includes('--santa')){
   const {insideB01}=await import('../../../trabajo/guia_interior_b01.mjs')
   const id='B01-T2110-804685549-01'
   const axis=tramos.find(r=>r.id===id)
   const {xy}=alts.find(r=>r.id===id && r.tipo==='Desvío')
   for(const i of [0,-1])assert.deepEqual(xy.at(i),axis.xy.at(i))
   const [[x,y],[u,v]]=xy, inset=.01, first=Math.hypot(u-x,v-y)
   assert(first>inset)
   const start=[x+(u-x)*inset/first,y+(v-y)*inset/first]
   const inner=[start,...xy.slice(1)]
   assert(!insideB01(x,y))
   assert(inner.every(([a,b])=>insideB01(a,b)))
   function expected(sense,trim=0){
     const find=tipo=>tests.find(t=>t.id===id && t.tipo===tipo && t.sense===sense)
     assert.equal(find('Eje').state,'Bloqueado')
     const ref=find('Desvío')
     return {metres:ref.metres-trim,steps:ref.steps+Math.ceil((first-trim)/.05)-Math.ceil(first/.05),jump:ref.jump}
   }
   const paths=[
     {id,xy,a:expected('Ida'),b:expected('Vuelta')},
     {id:id+'-interior',xy:inner,a:expected('Ida',inset),b:expected('Vuelta',inset)}
   ]
   await roundTrips('santa',paths)
   for(const r of paths)samples[r.id]=r.xy
 }
 if(process.argv.includes('--bolardos')){
   const paths=json('bolardos').ensayos.filter(r=>r.reproducirChrome)
   assert.deepEqual(paths.map(r=>r.id).sort(),['N6093975978-derecha','N6093975978-izquierda','lleida-T1910-T1909'])
   await roundTrips('bolardos',paths)
   for(const r of paths)samples[r.id]=r.xy
 }
 if(process.argv.includes('--lotes')){
   const lots=json('itinerarios')
   const points=JSON.parse(read('datos/puntos.json')).filter(p=>p.lot.startsWith('B01-'))
   assert.equal(points.length,13)
   assert.deepEqual(lots.map(r=>r.id).sort(),points.map(p=>p.lot).sort())
   const north=json('norte')
   assert.deepEqual(north.map(t=>t.id).sort(),['B01-T1912','B01-T2012'])
   const routes=lots.map(t=>t.xy?t:north.find(n=>n.id===t.id))
   assert.equal(routes.filter(r=>r?.xy).length,13)
   const metrics=r=>({steps:r.pasos,metres:r.metros,jump:r.salto})
   for(const r of routes){
     assert.deepEqual(r.xy[0],[-3,9])
     assert.deepEqual(r.destino,points.find(p=>p.lot===r.id).walk.slice(0,2))
     assert.deepEqual(r.xy.at(-1),r.destino)
     assert.equal(r.ida.choques+r.vuelta.choques,0)
     assert.equal(r.ida.exterior+r.vuelta.exterior,0)
   }
   await roundTrips('itinerarios',routes.map(r=>({id:r.id,xy:r.xy,a:metrics(r.ida),b:metrics(r.vuelta)})))
   samples.T2110=routes.find(t=>t.id==='B01-T2110').xy
 }
 if(process.argv.includes('--interior')){
   const lots=JSON.parse(read('datos/puntos.json')).filter(p=>p.lot.startsWith('B01-')).sort((a,b)=>b.walk[1]-a.walk[1])
   assert.equal(lots.length,13)
   const routes=[]
   for(const [i,{lot,walk,name}] of lots.entries()){
     await page.keyboard.press('b')
     await page.locator('[data-ruta="'+(i+1)+'"]').click()
     await page.locator('#guide').waitFor({timeout:5000})
     const label=await page.locator('#guide').innerText()
     assert(label.includes(name),label)
     const {corners,length}=await page.evaluate(()=>window.probe.route())
     assert.equal(parseInt(label),Math.ceil(length))
     const xy=corners.map(p=>[p.x,p.y])
     assert.deepEqual(xy[0],[-3,9])
     assert.deepEqual(xy.at(-1),walk.slice(0,2))
     const runs=await page.evaluate(({xy,id})=>{
       const p={x:-3,y:9}
       return [false,true].map(reverse=>window.runB01({xy,id,tipo:'Interior'},reverse,p))
     },{xy,id:lot})
     for(const r of runs){
       assert.equal(r.state,'Directo',lot)
       assert(Math.abs(r.metres-length)<1e-6)
     }
     routes.push({lot,xy,length,runs})
     await page.locator('#guide').click()
   }
   save('interior',{routes})
   console.log('Guía interior',routes.length,routes.reduce((n,r)=>n+2*r.length,0))
 }
 if(process.argv.includes('--acera')){
   const r=json('sur')
   const goals=JSON.parse(read('datos/puntos.json')).filter(p=>p.lot.startsWith('B01-')).sort((a,b)=>b.walk[1]-a.walk[1])
   const index=goals.findIndex(p=>p.lot===r.id)
   assert(index>=0 && r.id==='B01-T2008')
   const goal=goals[index]
   assert.deepEqual(r.xy.at(-1),goal.walk.slice(0,2))
   const i=r.xy.findIndex(([x,y])=>x===-60.1 && y===-288.8)
   assert(i>0)
   const xy=r.xy.slice(0,i+1)
   const [start,end]=xy.slice(-2)
   assert.deepEqual(start,[-56.3,-288.8])
   const runs=await page.evaluate(xy=>{
     const player={x:xy[0][0],y:xy[0][1]}
     const pair=[false,true].map(reverse=>window.runB01({xy,id:'T2008-acera',tipo:'Acera'},reverse,player))
     return {pair,error:Math.hypot(player.x-xy[0][0],player.y-xy[0][1])}
   },xy)
   assert(runs.error<1e-8)
   for(const t of runs.pair)assert(t.state==='Directo' && !t.hits && Math.abs(t.metres-513.5)<1e-6)
   const trials=[]
   for(const dt of [.025,.05,.09]){
     await page.evaluate(([x,y])=>{
       const {player:p,locate,redraw}=window.probe
       window.tickB01=()=>0
       Object.assign(p,{x,y,first:true,fwd:0,side:0})
       locate();redraw()
     },start)
     await page.keyboard.press('b')
     await page.locator('[data-ruta="'+(index+1)+'"]').click()
     await page.locator('#guide').waitFor({timeout:5000})
     assert((await page.locator('#guide').innerText()).includes(goal.name))
     await page.evaluate(()=>{document.querySelector('#toast').hidden=true})
     await page.keyboard.down('w')
     await page.evaluate(({dt,end})=>{
       const {player:p}=window.probe
       const guide=document.querySelector('#guide'),toast=document.querySelector('#toast')
       window.aceraResult=null
       let frames=0
       window.tickB01=()=>{
         if(window.aceraResult)return 0
         if(guide.hidden || p.x<=end[0]+1e-8 || frames>100){
           window.aceraResult={dt,frames,x:p.x,y:p.y,notice:toast.hidden?'':toast.textContent,closed:guide.hidden}
           return 0
         }
         p.yaw=-Math.PI/2
         frames++
         return Math.min(dt,(p.x-end[0])/2)
       }
     },{dt,end})
     await page.waitForFunction(()=>window.aceraResult)
     await page.keyboard.up('w')
     const t=await page.evaluate(()=>window.aceraResult)
     t.distance=Math.hypot(goal.walk[0]-t.x,goal.walk[1]-t.y)
     console.log('Acera',t)
     assert(t.closed && t.notice==='Has llegado · '+goal.name && t.distance<3)
     assert(t.x>=end[0]-1e-8 && t.x<start[0] && Math.abs(t.y-end[1])<1e-8)
     trials.push(t)
     await page.screenshot({path:path(dir+'acera-'+Math.round(dt*1000)+'.jpg'),quality:90})
   }
   save('acera',{xy,runs,trials})
 }
 if(pont){
   const control=await page.evaluate(xy=>{
     const p={x:xy[0][0],y:xy[0][1]}
     const runs=[false,true].map(reverse=>window.runB01({id:'Pont del Nin',tipo:'Ejes',xy},reverse,p))
     const laterals=[24,25,26.5].flatMap(x=>[318,323].map(y=>
       window.runB01({id:String([x,y]),tipo:'Jamba',xy:[[x,320.25],[x,y]]},false)))
     return {runs,laterals,error:Math.hypot(p.x-xy[0][0],p.y-xy[0][1])}
   },tunnel)
   assert(control.error<1e-8)
   assert(control.runs.every(t=>t.state==='Directo' && t.steps===978 && !t.hits))
   assert(control.laterals.every(t=>t.state==='Bloqueado' && t.metres>.5 && t.metres<1.3))
   const views=[['sant-antoni',15.25,320.25,Math.PI/2,.26],['placa-llarga',31.15,320.25,-Math.PI/2,.19],
     ['boveda',24.1,320.25,Math.PI/2,.31],['intrados',26.85,320.25,-Math.PI/2,.36]]
   for(const point of views){
     await page.evaluate(([id,x,y,yaw,pitch])=>{
       const {player,streets,locate,redraw}=window.probe
       if(!streets.free(x,y))throw Error('Vista ocupada '+id)
       Object.assign(player,{x,y,yaw,pitch,first:true,fwd:0,side:0})
       locate();redraw()
       return new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())))
     },point)
     await page.screenshot({path:path(dir+'pont-'+point[0]+'.jpg'),quality:95})
   }
   save('pont',{...control,views})
 }
 const rendered=[]
 for(const [name,route] of Object.entries(samples))for(const reverse of [false,true]){
   const line=reverse?route.toReversed():route
   const label=name+(reverse?'-vuelta':'-ida')
   await page.evaluate(line=>{
     const {player:p,streets,locate,redraw}=window.probe
     if(!streets.free(...line[0]))throw Error('Inicio ocupado')
     Object.assign(p,{x:line[0][0],y:line[0][1],pitch:.05,first:true,fwd:0,side:0})
     locate();redraw()
     let i=1,frames=0,prev=null,metres=0
     window.tickB01=()=>{
       if(!window.goB01 || window.resultB01)return 0
       const moved=prev?Math.hypot(p.x-prev[0],p.y-prev[1]):0
       metres+=moved
       if(i<line.length && Math.hypot(p.x-line[i][0],p.y-line[i][1])<1e-7)i++
       if(i===line.length || (prev && moved<1e-10) || frames>1500){
         window.resultB01={complete:i===line.length,frames,metres,x:p.x,y:p.y,street:document.querySelector('#where').textContent}
         return 0
       }
       const [x,y]=line[i]
       p.yaw=Math.atan2(x-p.x,p.y-y)
       prev=[p.x,p.y];frames++
       return Math.min(.09,Math.hypot(x-p.x,y-p.y)/2)
     }
     window.goB01=false;window.resultB01=null
   },line)
   await page.keyboard.down('w')
   await page.evaluate(()=>{window.goB01=true})
   await page.waitForFunction(()=>window.resultB01,null,{timeout:60000})
   await page.keyboard.up('w')
   const result=await page.evaluate(()=>window.resultB01)
   console.log(label,result)
   rendered.push({label,...result})
   await page.screenshot({path:path(dir+label+'.jpg'),quality:90})
   assert.equal(result.complete,pont || name!=='santantoni')
   if(pont && name==='santantoni'){
     assert(Math.hypot(result.x-line.at(-1)[0],result.y-line.at(-1)[1])<1e-7)
     assert(Math.abs(result.metres-48.75874)<1e-5)
   }
   assert(result.frames>1 && result.frames<=1500)
 }
 assert.deepEqual(errors,[])
 save('recorridos',{rendered})
}finally{await browser.close()}
