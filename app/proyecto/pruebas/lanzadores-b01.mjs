import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync,readFileSync} from 'node:fs'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {resolve,basename} from 'node:path'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import os from 'node:os'
const root=fileURLToPath(new URL('../../../',import.meta.url))
const output=resolve(root,'explora/pruebas/lanzadores')
mkdirSync(output,{recursive:true})
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
try {
 for(const [name,path] of [['centro','app/Vilanova.html'],['b01',process.argv[2]||'explora/Explorar.html']]){
  const page=await browser.newPage({viewport:{width:1280,height:720}})
  const errors=[],assets=new Set()
  page.on('pageerror',e=>errors.push(e.message))
  page.on('requestfailed',r=>errors.push(basename(r.url())))
  page.on('response',r=>{if(r.url().startsWith('file:'))assets.add(basename(fileURLToPath(r.url())))})
  const entry=resolve(root,path)
  const start=Date.now()
  await page.goto(pathToFileURL(entry).href)
  await page.locator('#hud').waitFor({timeout:60000})
  const boot=Date.now()-start
  await page.screenshot({path:resolve(output,name+'.jpg'),quality:90})
  const extended=name==='b01'
  if(extended){
    await page.keyboard.press('b')
    assert.equal(await page.locator('[data-viaje]').count(),14)
    await page.click('[data-ruta="2"]')
  }else{
    await page.keyboard.press('m')
    await page.click('#navigate')
  }
  const route=extended?'#guide':'#meters'
  await page.locator(route).waitFor()
  const initial=parseInt(await page.textContent(route))
  await page.keyboard.down('w')
  const times=await page.evaluate(async()=>{
    const times=[]
    let previous=performance.now()
    for(let i=0;i<42;i++){
      const now=await new Promise(r=>requestAnimationFrame(r))
      if(i>=2)times.push(now-previous)
      previous=now
    }
    return times.sort((a,b)=>a-b)
  })
  await page.waitForFunction(([selector,n])=>parseInt(document.querySelector(selector).textContent)<n,[route,initial],{timeout:12000})
  await page.keyboard.up('w')
  const end=parseInt(await page.textContent(route))
  await page.screenshot({path:resolve(output,name+'-ruta.jpg'),quality:90})
  if(extended)for(const item of ['base','P01','barrio','tipos','locales','cinema','mobiliari','mar','negocios'])assert(assets.has(item+'.js'),item)
  assert.deepEqual(errors,[])
  const summary={name,chrome:browser.version(),cpu:os.cpus()[0].model,sha256:createHash('sha256').update(readFileSync(entry)).digest('hex'),boot,assets:[...assets],initial,end,median:times[19],p95:times[37]}
  console.log(summary)
  writeFileSync(resolve(output,name+'.json'),JSON.stringify(summary,null,2))
  await page.close()
 }
} finally {await browser.close()}
