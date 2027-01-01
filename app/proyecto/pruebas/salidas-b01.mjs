/** Prueba del HTML local sin instrumentación ni sustitución del paquete. */
import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync,readFileSync} from 'node:fs'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {resolve,sep} from 'node:path'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import os from 'node:os'
const base=process.env.EXPLORA_JUEGO_B01
  ? pathToFileURL(resolve(process.env.EXPLORA_JUEGO_B01)+sep)
  : new URL('../../../explora/',import.meta.url)
const path=n=>fileURLToPath(new URL(n,base))
const read=n=>JSON.parse(readFileSync(path(n),'utf8').replace(/^\uFEFF/,''))
const original=process.argv.includes('--original')
const immediate=process.argv.includes('--inmediata')
const pont=!process.env.EXPLORA_JUEGO_B01 && readFileSync(path('Explorar.html'),'utf8').includes('id="patrimonio"')
const output=(pont?'pruebas/lanzadores-pont/':'pruebas/lanzadores/')+(immediate?'inmediata/':original?'lotes/':'interior/')
mkdirSync(path(output),{recursive:true})
const hash=createHash('sha256').update(readFileSync(path('juego.js'))).digest('hex')
const check=original?null:read(pont?'pruebas/chrome-pont-b01/interior.json':'pruebas/chrome-b01/interior.json')
if(check)assert.equal(check.sha256,hash,'Ejecutar marcha-chrome-b01.mjs --interior con el paquete actual')
const plans=original?read('pruebas/guia-lotes-b01.json'):check.routes
const lots=read('datos/puntos.json').filter(p=>p.lot.startsWith('B01-')).sort((a,b)=>b.walk[1]-a.walk[1])
assert.equal(lots.length,13)
const results=[],errors=[]
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
try{
  const page=await browser.newPage({viewport:{width:1280,height:720}})
  page.on('pageerror',e=>errors.push(e.message))
  page.on('requestfailed',r=>errors.push(r.failure()?.errorText))
  for(const [i,{lot,name}] of lots.entries()){
    await page.goto(new URL('Explorar.html',base).href)
    await page.locator('#hud').waitFor()
    await page.keyboard.press('b')
    const button=page.locator('[data-ruta="'+(i+1)+'"]')
    const row=await button.locator('..').innerText()
    assert(row.includes(lot.slice(4)) && row.includes(name),row)
    // Reproducir W entre el cierre síncrono y el evento close diferido.
    await page.evaluate(()=>{
      window.paseosClosed=new Promise(done=>document.querySelector('#paseos').addEventListener('close',()=>done(true),{once:true}))
    })
    if(immediate)await button.evaluate(b=>{
      b.click()
      window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW',key:'w',bubbles:true}))
    })
    else await button.click()
    await page.waitForFunction(()=>window.paseosClosed,null,{timeout:5000})
    const label=await page.locator('#guide').innerText()
    const initial=parseInt(label)
    const {xy}=plans.find(t=>(t.id??t.lot)===lot)
    const length=xy.slice(1).reduce((s,[x,y],j)=>s+Math.hypot(x-xy[j][0],y-xy[j][1]),0)
    assert.equal(initial,Math.ceil(length),label)
    assert(label.includes(name),label)
    if(!immediate)await page.keyboard.down('w')
    const {times,changes}=await page.evaluate(async()=>{
      const ticks=[],changes=[]
      const guide=document.querySelector('#guide')
      do{
        const t=await new Promise(resolve=>requestAnimationFrame(resolve))
        ticks.push(t)
        const metres=parseInt(guide.innerText)
        if(changes.at(-1)?.metres!==metres)changes.push({elapsed:t-ticks[0],metres})
      }while(ticks.length<43 || ticks.at(-1)-ticks[0]<2000)
      return {times:ticks.slice(3).map((t,j)=>t-ticks[j+2]),changes}
    })
    await page.keyboard.up('w')
    const end=parseInt(await page.locator('#guide').innerText())
    await page.screenshot({path:path(output+lot+'.jpg'),quality:88})
    console.log(lot,initial,end,Math.max(...times).toFixed(1))
    assert(Number.isFinite(end))
    if(immediate)assert(end<initial,lot)
    results.push({lot,initial,end,times,changes})
  }
  const timed=results.flatMap(r=>r.times).sort((a,b)=>a-b)
  const stats={samples:timed.length,median:timed[Math.ceil(timed.length*.5)-1],p95:timed[Math.ceil(timed.length*.95)-1],max:timed.at(-1),slow:timed.filter(t=>t>50).length}
  console.log(stats)
  const sha256=hash
  writeFileSync(path(output+'mediciones.json'),JSON.stringify({results,stats,errors,sha256,chrome:browser.version(),cpu:os.cpus()[0].model},null,2))
  assert.deepEqual(errors,[])
  if(!original)for(const {lot,initial,end,changes} of results){
    assert(end<initial,lot)
    assert(changes.every((c,i)=>c.metres<=(i?changes[i-1].metres:initial)),lot)
  }
}finally{await browser.close()}
