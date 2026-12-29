/** Genera la variante local de Explora y preserva el paquete previo a la integración. */
import assert from 'node:assert/strict'
import {buildSync} from '../app/proyecto/node_modules/esbuild/lib/main.js'
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
const root=fileURLToPath(new URL('../',import.meta.url))
const path=name=>fileURLToPath(new URL('../explora/'+name,import.meta.url))
const main=path('src/main.js'),game=path('juego.js')
const source=readFileSync(main,'utf8'),current=readFileSync(game)
const dep="import {insideB01,routeB01} from '../../trabajo/guia_interior_b01.mjs'"
const old='   route=streets.route(state,landing(goal))'
const change=`   const interior=puntos.includes(goal)&&goal.lot.startsWith('B01-T')&&insideB01(state.x,state.y)
   route=interior?routeB01(streets,state,landing(goal),turn?null:route):streets.route(state,landing(goal))`
function compile(contents){
  return Buffer.from(buildSync({absWorkingDir:root,stdin:{contents,resolveDir:path('src'),sourcefile:'main.js'},
    bundle:true,format:'iife',platform:'browser',minify:true,target:'es2022',legalComments:'inline',
    write:false,nodePaths:['app/proyecto/node_modules'],
    banner:{js:'/*'+readFileSync(path('../app/proyecto/node_modules/three/LICENSE'),'utf8')+'*/'}
  }).outputFiles[0].contents)
}
const installed=source.includes(dep)
const previous=change.replace(',turn?null:route','')
if(installed)assert(source.includes(change)||source.includes(previous))
else assert.equal(source.split(old).length,2)
const routed=installed?source.replace(previous,change):dep+'\n'+source.replace(old,change)
// close() ya detuvo el movimiento. No descartar las teclas pulsadas después.
const handler="d.onclose=()=>{if(d.id!=='paseos')stop();redraw()}"
const next=routed.replace('d.onclose=()=>{stop();redraw()}',handler)
assert(next.includes(handler))
const bundle=compile(next)
const hash=v=>createHash('sha256').update(v).digest('hex')
const backup=path('pruebas/guia-'+hash(current).slice(0,16)+'/')
mkdirSync(backup,{recursive:true})
console.log('Anterior',hash(current),'Candidato',hash(bundle))
writeFileSync(path('pruebas/guia-candidata.js'),bundle)
if(process.argv.includes('--instalar') && !bundle.equals(current)){
  const verified=JSON.parse(readFileSync(path('pruebas/chrome-b01/interior.json'),'utf8'))
  assert.equal(verified.sha256,hash(bundle),'Ensayar primero con --candidata --interior')
  assert.equal(verified.routes.length,13)
  if(!installed)assert(compile(source).equals(current),'Paquete previo distinto del código local')
  for(const [name,data] of [['main.js',Buffer.from(source)],['juego.js',current]]){
    if(existsSync(backup+name))assert(readFileSync(backup+name).equals(data))
    else writeFileSync(backup+name,data,{flag:'wx'})
  }
  assert(readFileSync(game).equals(current)&&readFileSync(main,'utf8')===source)
  if(next!==source)writeFileSync(main,next)
  writeFileSync(game,bundle)
  assert(compile(readFileSync(main,'utf8')).equals(readFileSync(game)))
}
