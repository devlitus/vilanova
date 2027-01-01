/** Comparación de A-62. Solo se instrumentan las respuestas del navegador aislado. */
import {chromium} from '../app/proyecto/node_modules/playwright-core/index.mjs'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {join,resolve} from 'node:path'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

const local = name=>fileURLToPath(new URL('../explora/'+name,import.meta.url))
const copia=process.env.EXPLORA_JUEGO_B01
const juego=copia?resolve(copia):local('')
const dir = copia?'pruebas/capilla-web-b01/combinada/':'pruebas/capilla-web-b01/'
mkdirSync(local(dir),{recursive:true})
const sha = data=>createHash('sha256').update(data).digest('hex')
const bundle = readFileSync(join(juego,'juego.js'),'utf8')
function match(regex){
  const found=[...bundle.matchAll(regex)]
  assert.equal(found.length,1,'Revisar el punto de prueba '+regex)
  return found[0]
}
const [anchor]=match(/let [\w$]+=location\.hash\.slice\(1\)/g)
const [,walk,grid,player]=match(/([\w$]+)\(([\w$]+),([\w$]+),\3\.yaw,\3\.fwd,\3\.side,[\w$]+\*\(\3\.run\?5\.8:2\)\)/g)
const [,dirty,snap]=match(/\.mini\(\),([\w$]+)=([\w$]+)=!1\}await /g)
const [,locate]=match(/function ([\w$]+)\(\)\{let [\w$]+=17;[^{}]*for\(let [\w$]+ of [\w$]+\)if\([\w$]+\.walk\)/g)
const expose='window.capilla={grid:'+grid+',player:'+player+',walk:'+walk+
  ',draw:()=>{'+locate+'();'+dirty+'='+snap+'=true}};'
const probe=bundle.replace(anchor,()=>expose+anchor)
const catalogo=JSON.parse(readFileSync(local('pruebas/accesos-catalogo-b01.json'),'utf8'))
const {xy}=catalogo.results.find(p=>p.ref==='A-62')
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
const report={chrome:browser.version(),juego:sha(bundle),tomas:[]}
const errores=[]
try{
  for(const etapa of ['antes','despues']){
    const paquete=etapa==='antes'?local('datos/base.js'):
      copia?join(juego,'datos/base-web-b01.js'):local(dir+'datos/base.js')
    const bases=[]
    const page=await browser.newPage({viewport:{width:1000,height:800}})
    page.on('pageerror',e=>errores.push(e.message))
    page.on('requestfailed',r=>errores.push(r.url()))
    await page.route('**/*',r=>{
      const url=new URL(r.request().url()), name=url.pathname.slice(1)
      if(url.origin!=='http://127.0.0.1' || !/^(?:Explorar\.html|juego\.js|src\/style\.css|datos\/[\w-]+\.(?:png|js|jpg))$/.test(name))
        return r.abort()
      if(name==='juego.js')return r.fulfill({contentType:'text/javascript',body:probe})
      if(/^datos\/base(-web-b01)?\.js$/.test(name)){
        bases.push(name)
        return r.fulfill({path:paquete})
      }
      return r.fulfill({path:join(juego,name)})
    })
    await page.goto('http://127.0.0.1/Explorar.html')
    await page.waitForFunction(()=>window.capilla && !document.querySelector('#hud').hidden)
    const marcha=await page.evaluate(xy=>{
      const {grid,walk,player}=window.capilla
      let metros=0,pasos=0
      for(const [x,y] of [...xy,...xy.toReversed()]){
        let d
        while((d=Math.hypot(x-player.x,y-player.y))>1e-8){
          const paso=Math.min(.05,d)
          const avance=walk(grid,player,Math.atan2(x-player.x,player.y-y),1,0,paso)
          if(avance<paso-1e-10||!grid.free(player.x,player.y)||++pasos>10000)throw Error('Paso bloqueado')
          metros+=avance
        }
      }
      return {metros,pasos,x:player.x,y:player.y}
    },xy)
    console.log(etapa,marcha)
    assert.equal(bases.length,1)
    if(copia)assert.equal(bases[0],'datos/base-web-b01.js')
    report[etapa]={paquete:sha(readFileSync(paquete)),bases,marcha}
    for(const [nombre,distancia,lado,pitch] of [
      ['entrada',4.30,0,.135],['remate',4.30,0,1.015],['lateral',3.65,-4.1,.42]
    ]){
      const n=Math.hypot(3.18,8.126)
      const x=45.681+(3.18*lado-8.126*distancia)/n,y=-40.892+(-8.126*lado-3.18*distancia)/n
      const pose={x,y,yaw:Math.atan2(45.681-x,y+40.892),pitch,first:true}
      await page.evaluate(async p=>{
        const {grid,player,draw}=window.capilla
        if(!grid.free(p.x,p.y))throw Error('Cámara en celda ocupada')
        Object.assign(player,p)
        draw()
        await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
      },pose)
      const foto=etapa+'-'+nombre+'.jpg'
      const data=await page.screenshot({path:local(dir+foto),quality:92})
      report.tomas.push({foto,pose,sha:sha(data)})
    }
    await page.close()
  }
  assert.deepEqual(errores,[])
  assert.deepEqual(report.antes.marcha,report.despues.marcha)
  assert.notEqual(report.antes.paquete,report.despues.paquete)
  for(let i=0;i<3;i++)assert.notEqual(report.tomas[i].sha,report.tomas[i+3].sha)
  const ficha=await browser.newPage({viewport:{width:1536,height:942}})
  const fila=(etapa,titulo)=>'<h2>'+titulo+'</h2><section>'+report.tomas.filter(t=>t.foto.startsWith(etapa)).map(t=>
    '<img src="data:image/jpeg;base64,'+readFileSync(local(dir+t.foto)).toString('base64')+'">').join('')+'</section>'
  await ficha.setContent(`<style>body{background:#102729;color:#fffbef;margin:0 12px;font:16px Arial}
    h2{margin:0;line-height:60px;font-size:23px;font-weight:600}
    section{display:flex;gap:6px}img{width:500px;height:400px}</style>`+
    fila('antes','Sant Sebastià 7B   ·   Antes')+fila('despues','Sant Sebastià 7B   ·   Después'))
  await ficha.screenshot({path:local(dir+'Capilla-web-B01.jpg'),quality:95})
  writeFileSync(local(dir+'control.json'),JSON.stringify(report,null,2))
}finally{
  await browser.close()
}
