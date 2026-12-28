import {streets,origen,run,json,dist,file} from './accesos_b01.mjs'
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'

// Diagnóstico de la propuesta de Streets.route. No altera la navegación.
const lots=json('explora/datos/puntos.json').filter(p=>p.lot.startsWith('B01-'))
const point=([x,y])=>({x,y})
const results=[]
for(const {lot:id,walk} of lots){
  const destino=walk.slice(0,2)
  const proposal=streets.route(point(origen),point(destino))
  if(!proposal){results.push({id,estado:'Sin ruta'});continue}
  const xy=proposal.corners.map(({x,y})=>[x,y])
  const gap=dist(xy.at(-1),destino)
  const player=point(origen)
  const ida=run(player,xy)
  const vuelta=ida?run(player,xy.toReversed()):null
  results.push({id,xy,gap,ida,vuelta,error:dist([player.x,player.y],origen)})
  console.log(id,ida?.metros.toFixed(2),gap.toFixed(3),ida?.exterior.toFixed(2),ida?.fuera.toFixed(2),ida?.choques,vuelta?.choques)
}
assert.equal(results.length,13)
writeFileSync(file('explora/pruebas/guia-lotes-b01.json'),JSON.stringify(results)+'\n')
