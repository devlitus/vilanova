import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
import {createHash} from 'node:crypto'
import {chromium} from 'playwright-core'
import {dist,file} from '../../../trabajo/accesos_b01.mjs'

// Instrumentar exclusivamente la respuesta en memoria. Comprobar ida y regreso sin reinicio.
export async function verificarMarcha(cases){
  const dir=resolve(process.env.EXPLORA_JUEGO_B01 || fileURLToPath(file('explora/')))
  const bundle=readFileSync(resolve(dir,'juego.js'),'utf8')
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
      return r.fulfill({path:resolve(dir,name)})
    })
    await page.goto('http://127.0.0.1/Explorar.html')
    await page.waitForFunction(()=>window.paseo && document.querySelector('#hud')?.hidden===false)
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
    console.log('Chrome',browser.version(),sha256,chrome.length*2,'trayectos')
    return {sha256,version:browser.version(),chrome}
  }finally{await browser.close()}
}
