/** Preparar sin instalar. --solo-menu omite las dos intervenciones de geometría.
 * --ensayar prueba instalación y retirada en una copia de los archivos afectados.
 * --instalar exige las pruebas de la candidata. --restaurar preserva cambios ajenos.
 */
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {copyFileSync,cpSync,existsSync,mkdirSync,mkdtempSync,readFileSync,renameSync,writeFileSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {build} from '../app/proyecto/node_modules/esbuild/lib/main.js'

const root = fileURLToPath(new URL('../', import.meta.url))
const live = join(root, 'explora')
const work = join(live, 'pruebas/patrimonio-web-b01')
const candidate = join(work, 'candidata')
const backup = join(work, 'original')
const action = process.argv[2] || '--preparar'
assert(process.argv.length <= 3 && ['--preparar','--solo-menu','--ensayar','--instalar','--restaurar'].includes(action))
const menu = action === '--solo-menu'
const read = path => readFileSync(path, 'utf8')
const json = path => JSON.parse(read(path))
const hash = data => createHash('sha256').update(data).digest('hex')
const digest = path => existsSync(path) ? hash(readFileSync(path)) : null
const originals = ['datos/base.js','datos/barrio.js','datos/frentes.json']
const web = ['datos/base-web-b01.js','datos/barrio-web-b01.js']
const files = [...web,'src/barrio.js','src/modelos.js','src/main.js','src/index.html','src/style.css','Explorar.html','juego.js']
const manifest = dir => Object.fromEntries([...files,...originals].map(name => [name,digest(join(dir,name))]))
const signature = join(work, 'original.json')
const prepared = join(work, 'candidata.json')
const report = join(candidate, 'pruebas/paseos-patrimonio.json')
const record = (path, data) => writeFileSync(path, JSON.stringify(data,null,2)+'\n')

function patch(file, changes) {
  const path = join(candidate,file)
  let source = read(path)
  for (const [before,after] of changes) {
    assert.equal(source.split(before).length,2,'Revisar '+file+' / '+before)
    source = source.replace(before, () => after)
  }
  writeFileSync(path,source)
}

async function compile(dir) {
  const modules = join(root,'app/proyecto/node_modules')
  const result = await build({
    absWorkingDir:root,entryPoints:[join(dir,'src/main.js')],bundle:true,format:'iife',
    platform:'browser',minify:true,target:'es2022',legalComments:'inline',write:false,
    nodePaths:[modules],banner:{js:'/*'+read(join(modules,'three/LICENSE'))+'*/'},
    // En la copia de prueba los directorios hermanos siguen en la raíz real.
    plugins:[{name:'raiz',setup(b) {
      b.onResolve({filter:/^\.\.\/\.\.\/(app|trabajo)\//}, a => ({path:resolve(live,'src',a.path)}))
    }}]
  })
  return Buffer.from(result.outputFiles[0].contents)
}

function getRoutes() {
  const catalog = {
    'A-31':['Teatre Principal','3147801CF9634N'],
    'A-62':['Capella de Sant Sebastià','3345331CF9634N'],
    'A-64':['Can Jenaro Ferrer i Vidal','3248511CF9634N'],
    'A-66':['Casa Escofet','3248817CF9634N'],
    'A-76':['Casa Boix o Can Jaumet','3347810CF9634N']
  }
  const {results} = json(join(live,'pruebas/accesos-catalogo-b01.json'))
  const vila = json(join(live,'datos/lugares.json'))[0]
  assert.equal(vila.id,'P01')
  assert.deepEqual(results.map(r=>r.ref).sort(),Object.keys(catalog))
  return results.map(({ref,finca,via,xy,parada,frente,ida,vuelta,margenRestricciones,margenBolardos,margenPerimetro}) => {
    const [name,expected] = catalog[ref]
    assert.equal(finca,expected)
    assert.deepEqual(xy[0],vila.walk.slice(0,2))
    assert.deepEqual(xy.at(-1),parada)
    assert.equal(ida.choques+vuelta.choques+ida.exterior+vuelta.exterior,0)
    assert(margenRestricciones>=1 && margenBolardos>=1 && margenPerimetro>0)
    let metros = 0
    for (let i=1;i<xy.length;i++) {
      const d = Math.hypot(xy[i][0]-xy[i-1][0],xy[i][1]-xy[i-1][1])
      assert(d>0)
      metros += d
    }
    assert(Math.abs(metros-ida.metros)<1e-6 && Math.abs(metros-vuelta.metros)<1e-6)
    assert(Math.abs(Math.hypot(frente[0]-parada[0],frente[1]-parada[1])-1.5)<1e-6)
    return {ref,name,via,walk:parada,frente,metros,puntos:xy.map(([x,y])=>({x,y}))}
  })
}

function addMenu() {
  const routes = getRoutes()
  for (const file of ['src/index.html','Explorar.html']) {
    patch(file,[
      ['<details id="comercios">',`<details id="patrimonio">
<summary>Patrimonio · 5 paseos desde la Vila</summary>
<p>Al elegir una ruta vuelves a la Plaça de la Vila. Sigue las marcas doradas hasta la parada exterior. Es una aproximación del juego. Los accesos reales están sin verificar.</p>
<div id="fincas"></div></details>
<details id="comercios">`],
      ['<b>B</b> abre los paseos por Centrevila.', '<b>B</b> abre los paseos por Centrevila. En Patrimonio puedes salir de la Plaça de la Vila hacia cinco paradas exteriores.']
    ])
  }
  const css = join(candidate,'src/style.css')
  writeFileSync(css,read(css).replaceAll('#callesDetalle,#listaLocales','#callesDetalle,#listaLocales,#fincas')
    .replace('#comercios summary,','#patrimonio summary,#comercios summary,')
    .replace('#listaLocales small,','#fincas small,#listaLocales small,')
    .replace('#listaLocales span{','#fincas span,#listaLocales span{')
    + '\n#patrimonio p{margin:0 0 12px;font-size:14px;line-height:1.45}\n#fincas b{min-width:0;overflow-wrap:anywhere}\n')
  patch('src/main.js',[
    // close() ya detiene la marcha. Escape dispara cancel antes del cierre nativo.
    // El evento close diferido podría borrar una tecla pulsada al reanudar el paseo.
    ["d.onclose=()=>{if(d.id!=='paseos')stop();redraw()}","d.oncancel=stop;d.onclose=redraw"],
    ['const $=s=>',`import {seguirPaseo,menuPatrimonio} from '../../trabajo/paseos_patrimonio_b01.mjs'
const patrimonio=${JSON.stringify(routes)}
const $=s=>`],
    ["   if(distance(state,landing(goal))<3){notify('Has llegado · '+goal.name);cancel();return}",`   const exterior=patrimonio.includes(goal)
   if(distance(state,landing(goal))<(exterior ? .8 : 3)){
     if(exterior){
       stop()
       const [x,y]=goal.frente
       state.yaw=Math.atan2(x-state.x,state.y-y)
       state.pitch=.22
       snap=true
     }
     notify((exterior?'Parada exterior · ':'Has llegado · ')+goal.name)
     cancel()
     return
   }`],
    ['   route=interior?', '   route=exterior?seguirPaseo(goal,state):interior?'],
    ["icon('route')+Math.ceil(route.length)+' m · '", "icon('route')+(route.desvio>2?'Retoma las marcas · ':Math.ceil(route.length)+' m · ')"],
    [" bind('barrio',()=>{show('paseos');",` bind('barrio',()=>{
   const enVila=distance(state,landing(places[0]))===0
   menuPatrimonio($('fincas'),patrimonio,enVila,p=>{if(!enVila)jump(places[0]);navigate(p)})
   show('paseos');`]
  ])
}

async function prepare() {
  const before = manifest(live)
  assert(web.every(f=>before[f]===null),'La variante ya existe. Revisar antes de sustituirla.')
  assert((await compile(live)).equals(readFileSync(join(live,'juego.js'))),'Paquete previo distinto de las fuentes')
  mkdirSync(join(backup,'src'),{recursive:true})
  mkdirSync(join(backup,'datos'),{recursive:true})
  if (!existsSync(signature)) {
    for (const [name,value] of Object.entries(before)) if (value) copyFileSync(join(live,name),join(backup,name))
    record(signature,before)
  }
  assert.deepEqual(before,json(signature))
  assert.deepEqual(manifest(backup),before)
  // Conservar los ensayos previos aparte para no mezclar vistas y datos de versiones distintas.
  if(existsSync(join(candidate,'pruebas')))renameSync(join(candidate,'pruebas'),join(work,'ensayo-previo-'+Date.now()))
  mkdirSync(join(candidate,'pruebas'),{recursive:true})
  for (const name of ['src','datos','Explorar.html']) cpSync(join(live,name),join(candidate,name),{recursive:true})
  if(menu)for(const name of web)if(existsSync(join(candidate,name)))renameSync(join(candidate,name),join(work,'previo-'+Date.now()+'-'+name.slice(6)))
  if (!menu) {
    const run = args => execFileSync('python',['-X','utf8','-B',...args],{cwd:root,stdio:'inherit'})
    run(['trabajo/pont_web_b01.py','--destino',candidate])
    run(['trabajo/capilla_web_b01.py','--datos',join(candidate,'datos')])
    for (const [i,name] of web.entries()) {
      const path = join(candidate,originals[i])
      assert.notEqual(digest(path),before[originals[i]])
      copyFileSync(path,join(candidate,name))
      copyFileSync(join(backup,originals[i]),path)
    }
    assert.notEqual(digest(join(candidate,'src/barrio.js')),before['src/barrio.js'])
    patch('src/modelos.js',[["el.src='datos/'+id+'.js'","el.src='datos/'+id+(id==='base'||id==='barrio'?'-web-b01':'')+'.js'"]])
  }
  addMenu()
  writeFileSync(join(candidate,'juego.js'),await compile(candidate))
  const after = manifest(candidate)
  for (const f of originals) assert.equal(after[f],before[f])
  assert.deepEqual(manifest(live),before)
  record(prepared,{menu,after})
  console.log(candidate,after['juego.js'])
}

async function apply(install,dir=live) {
  const {menu,after} = json(prepared), before = json(signature)
  assert(!menu,'Solo se puede instalar la candidata completa')
  assert.deepEqual(manifest(backup),before)
  if (install) {
    assert.deepEqual(manifest(candidate),after)
    if(dir===live){
      const ensayo=json(join(work,'reversion.json'))
      assert.deepEqual(ensayo.before,before)
      assert.deepEqual(ensayo.restored,before)
      assert.deepEqual(ensayo.after,after)
    }
    const paseo = json(report)
    assert.deepEqual(paseo.files,after,'Ensayar primero la candidata completa')
    assert.deepEqual(paseo.visits.map(v=>v.ref),getRoutes().map(v=>v.ref))
    assert.deepEqual(paseo.visits.map(v=>v.street),getRoutes().map(v=>v.via))
    const test = name => json(join(candidate,'pruebas',name+'.json'))
    const lanzamiento=test('lanzadores/b01')
    assert.equal(lanzamiento.sha256,after['Explorar.html'])
    assert(lanzamiento.end<lanzamiento.initial)
    for (const modo of ['interior','inmediata']) {
      const result = test('lanzadores/'+modo+'/mediciones')
      assert.equal(result.sha256,after['juego.js'])
      assert.deepEqual(result.errors,[])
      assert.equal(new Set(result.results.map(r=>r.lot)).size,13)
      assert(result.results.every(r=>r.end<r.initial))
    }
    const marcha=name=>{
      const result=test('chrome-b01/'+name)
      assert.equal(result.sha256,after['juego.js'])
      assert.deepEqual(result.packages,Object.fromEntries(web.map(key=>[key,after[key]])))
      return result
    }
    const comparacion=marcha('comparacion')
    assert.equal(comparacion.tests.length,1454)
    assert.equal(comparacion.changes.length,6)
    assert.equal(marcha('interior').routes.length,13)
    assert.equal(marcha('circuitos').summaries.reduce((n,r)=>n+r.runs.length,0),1332)
    assert.equal(marcha('patrimonio-revisado').runs.length,98)
    assert.equal(marcha('pont').runs.length,2)
    const pasos=marcha('recorridos').rendered.filter(r=>r.label.startsWith('santantoni-'))
    assert.equal(pasos.length,2)
    assert(pasos.every(r=>r.complete))
    const capilla=json(join(live,'pruebas/capilla-web-b01/combinada/control.json'))
    assert.equal(capilla.juego,after['juego.js'])
    assert.equal(capilla.despues.paquete,after[web[0]])
    assert((await compile(candidate)).equals(readFileSync(join(candidate,'juego.js'))))
  }
  const target = install ? after : before
  const source = install ? candidate : backup
  const current = manifest(dir)
  // Una restauración también acepta una instalación interrumpida.
  for (const name of Object.keys(before)) {
    assert(current[name]===before[name] || (!install && current[name]===after[name]),'Cambio ajeno en '+name)
  }
  for (const name of install ? files : files.toReversed()) {
    if (current[name]===target[name]) continue
    const path = join(dir,name)
    assert.equal(digest(path),current[name])
    if (target[name]===null) {
      renameSync(path,join(work,'retirado-'+Date.now()+'-'+name.slice(6)))
    } else {
      const tmp = join(work,'cambio-'+process.pid+'.tmp')
      copyFileSync(join(source,name),tmp)
      assert.equal(digest(tmp),target[name])
      renameSync(tmp,path)
    }
  }
  assert.deepEqual(manifest(dir),target)
  console.log(dir,install?'Instalación':'Restauración',target['juego.js'])
}

if (action==='--ensayar') {
  const prueba=mkdtempSync(join(work,'reversion-'))
  const before=json(signature)
  assert.deepEqual(manifest(live),before)
  cpSync(backup,prueba,{recursive:true})
  await apply(true,prueba)
  await apply(false,prueba)
  assert.deepEqual(manifest(live),before)
  record(join(work,'reversion.json'),{prueba,before,after:json(prepared).after,restored:manifest(prueba)})
} else if (action==='--instalar' || action==='--restaurar') await apply(action==='--instalar')
else await prepare()
