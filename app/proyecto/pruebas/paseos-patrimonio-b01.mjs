/** Menú local sin cambios. Segunda carga con una sonda únicamente en memoria. */
import assert from 'node:assert/strict'
import {chromium} from 'playwright-core'
import {existsSync,readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {createHash} from 'node:crypto'
import {verificarMarcha} from './verificar-marcha-b01.mjs'

const live=fileURLToPath(new URL('../../../explora/',import.meta.url))
const work=join(live,'pruebas/patrimonio-web-b01')
const candidate=process.argv.includes('--candidata')
const dir=candidate?join(work,'candidata'):live
const out=join(dir,'pruebas')
mkdirSync(out,{recursive:true})
const json=path=>JSON.parse(readFileSync(path,'utf8'))
const {menu,after}=json(join(work,'candidata.json'))
const {results}=json(join(live,'pruebas/accesos-catalogo-b01.json'))
const digest=path=>existsSync(path)?createHash('sha256').update(readFileSync(path)).digest('hex'):null
const check=()=>{
  const files=Object.fromEntries(Object.keys(after).map(name=>[name,digest(join(dir,name))]))
  assert.deepEqual(files,after)
  return files
}
check()
process.env.EXPLORA_JUEGO_B01=resolve(dir)
const walk=await verificarMarcha(results)
assert.equal(walk.sha256,after['juego.js'])
const bundle=readFileSync(join(dir,'juego.js'),'utf8')
function match(pattern){
  const found=[...bundle.matchAll(pattern)]
  assert.equal(found.length,1,pattern.toString())
  return found[0]
}
const [anchor]=match(/let [\w$]+=location\.hash\.slice\(1\)/g)
const [,move,streets,player]=match(/([\w$]+)\(([\w$]+),([\w$]+),\3\.yaw,\3\.fwd,\3\.side,[\w$]+\*\(\3\.run\?5\.8:2\)\)/g)
const [,route]=match(/,?!([\w$]+)\)\{[\w$]+\("Sin paso desde este punto/g)
const [,guide]=match(/function ([\w$]+)\([\w$]+=!1\)\{if\(![\w$]+\)return;[\w$]+=0;let [\w$]+=[\w$]+\.includes\(/g)
const [,locate]=match(/function ([\w$]+)\(\)\{let [\w$]+=17;[^{}]*for\(let [\w$]+ of [\w$]+\)if\([\w$]+\.walk\)/g)
const [,chart,dirty,snap]=match(/([\w$]+)\.mini\(\),([\w$]+)=([\w$]+)=!1\}await /g)
const exposed='window.probe={walk:'+move+',streets:'+streets+',player:'+player+',guide:'+guide+',route:()=>'+route+
  ',refresh:()=>{'+locate+'();'+chart+'.mini();'+dirty+'='+snap+'=true}};'
const probe=bundle.replace(anchor,()=>exposed+anchor)
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
const errors=[],visits=[]
try {
  const page=await browser.newPage({viewport:{width:1280,height:800}})
  page.on('pageerror',e=>errors.push(e.message))
  page.on('requestfailed',r=>errors.push(r.url()))
  const assets=new Set()
  page.on('response',r=>assets.add(new URL(r.url()).pathname.split('/').pop()))
  const start=async()=>{
    await page.goto(pathToFileURL(join(dir,'Explorar.html')).href)
    await page.locator('#hud').waitFor({timeout:60000})
    assert(await page.evaluate(()=>document.querySelector('#patrimonio p').innerText.includes('accesos reales')))
  }
  async function open(){
    await page.keyboard.press('b')
    await page.locator('#paseos').waitFor()
    if(!await page.locator('#patrimonio').evaluate(el=>el.open))await page.click('#patrimonio summary')
    assert.equal(await page.locator('[data-patrimonio]').count(),5)
    assert.equal(await page.locator('[data-ruta]').count(),14)
    assert.equal(await page.locator('[data-viaje]').count(),14)
  }
  const button=ref=>page.locator('[data-patrimonio="'+ref+'"]')
  const label=()=>page.locator('#guide').innerText()
  await start()
  await open()
  for (const width of [390,1280]){
    await page.setViewportSize({width,height:840})
    assert(await page.locator('#fincas').evaluate(el=>el.scrollWidth<=el.clientWidth))
    await page.screenshot({path:join(out,'patrimonio-menu-'+width+'.png')})
  }
  for(const [i,r] of results.entries()){
    if(i)await open()
    const b=button(r.ref)
    assert.equal(await b.innerText(),i?'Salir desde la Vila':'Ruta a pie')
    const name=await b.locator('..').locator('b').evaluate(el=>el.childNodes[1].textContent)
    await b.click()
    assert.equal(await label(),Math.ceil(r.ida.metros)+' m · '+name)
    await page.keyboard.press('m')
    await page.locator('#atlas').waitFor()
    if(!i)await page.screenshot({path:join(out,'patrimonio-mapa.png')})
    // Pulsar W en cuanto se quite open, antes del evento close diferido.
    await page.evaluate(()=>{
      const dialog=document.querySelector('#atlas')
      const observer=new MutationObserver(()=>{
        if(dialog.open)return
        observer.disconnect()
        window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW',key:'w',bubbles:true}))
      })
      observer.observe(dialog,{attributes:true,attributeFilter:['open']})
    })
    await page.keyboard.press('Escape')
    await page.locator('#atlas').waitFor({state:'hidden'})
    assert(await page.isVisible('#guide'))
    await page.waitForFunction(n=>parseInt(document.querySelector('#guide').innerText)<n,Math.ceil(r.ida.metros))
    await page.keyboard.up('w')
    if(!i){
      await page.keyboard.down('w')
      await page.keyboard.press('m')
      await page.locator('#atlas').waitFor()
      const before=await label()
      await page.keyboard.press('Escape')
      await page.locator('#atlas').waitFor({state:'hidden'})
      await page.evaluate(async()=>{
        for(let i=0;i<75;i++)await new Promise(r=>requestAnimationFrame(r))
      })
      assert.equal(await label(),before,'Marcha involuntaria tras cerrar el mapa')
      await page.keyboard.up('w')
    }
    await page.keyboard.press('Escape')
    assert(!await page.isVisible('#guide'))
  }
  for(const pkg of ['base','barrio']){
    assert(assets.has(pkg+(menu?'':'-web-b01')+'.js'))
    if(!menu)assert(!assets.has(pkg+'.js'))
  }
  // Instrumentar solo la segunda carga. La marcha recorre el trazado exacto sin teletransportes.
  await page.route('**/juego.js',r=>r.fulfill({contentType:'text/javascript',body:probe}))
  await start()
  for(const r of results){
    await open()
    await button(r.ref).click()
    const xy=await page.evaluate(()=>window.probe.route().corners.map(p=>[p.x,p.y]))
    assert.deepEqual(xy,r.xy)
    const result=await page.evaluate(({xy,frente,ref})=>{
      const {player:p,streets,walk,guide,route}=window.probe
      const label=()=>document.querySelector('#guide').innerText
      const initial=label()
      if(p.x!==-3||p.y!==9)throw Error('Inicio incorrecto')
      if(ref==='A-31'){
        for(const sign of [1,-1]){
          for(let k=0;k<65;k++)walk(streets,p,0,sign,0,.05)
          guide()
          if(sign===1 && !label().startsWith('Retoma'))throw Error('Sin aviso de desvío')
          if(sign===-1 && label()!==initial)throw Error('No recupera la guía')
        }
      }
      let steps=0,metres=0,delta=0
      for(const [x,y] of xy.slice(1)){
        while(Math.hypot(x-p.x,y-p.y)>1e-8){
          const step=Math.min(.05,Math.hypot(x-p.x,y-p.y))
          const moved=walk(streets,p,Math.atan2(x-p.x,p.y-y),1,0,step)
          if(++steps>10000||moved<step-1e-10)throw Error('Colisión '+ref)
          metres+=moved
          delta+=moved
          if(delta>.8 && route()){
            guide()
            delta=0
            if(route() && (route().desvio>1e-7||Math.abs(route().length+metres-argumentsLength(xy))>1e-6))throw Error('Distancia incorrecta '+ref)
          }
        }
      }
      if(route())guide()
      window.probe.refresh()
      const street=document.querySelector('#where').innerText
      if(!street||street==='Plaça de la Vila')throw Error('Localización incorrecta '+ref)
      const msg=document.querySelector('#toast').innerText
      if(route()||!msg.startsWith('Parada exterior'))throw Error('Llegada incorrecta')
      const yaw=Math.atan2(frente[0]-p.x,p.y-frente[1])
      const error=Math.acos(Math.cos(yaw-p.yaw))
      if(error>.6)throw Error('Orientación incorrecta')
      return {ref,steps,metres,msg,error,street}
      function argumentsLength(line){
        return line.slice(1).reduce((s,[x,y],i)=>s+Math.hypot(x-line[i][0],y-line[i][1]),0)
      }
    },r)
    assert.equal(result.steps,r.ida.pasos)
    visits.push(result)
    await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))
    await page.screenshot({path:join(out,'patrimonio-'+r.ref+'.jpg'),quality:90})
  }
  assert.deepEqual(errors,[])
  const report={files:check(),chrome:browser.version(),assets:[...assets],visits,walk}
  writeFileSync(join(out,'paseos-patrimonio.json'),JSON.stringify(report,null,2)+'\n')
  console.table(visits)
} finally { await browser.close() }
