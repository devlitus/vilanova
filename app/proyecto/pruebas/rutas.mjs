import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {plazas,Streets,walk,distance} from '../src/ciudad.js'
import {Euler,Vector3} from 'three'
const grid=new Streets(readFileSync('modelos/paso.bin'))
let count=0
for(const end of plazas){
  for(const start of plazas){
    if(start===end)continue
    const path=grid.route(start,end)
    assert(path, start.name+' → '+end.name)
    const p={x:start.x,y:start.y}
    for(const next of path.corners.slice(1)){
      const length=distance(p,next)
      assert(grid.clear(p,next), 'Segmento bloqueado hacia '+end.name)
      const yaw=Math.atan2(next.x-p.x,p.y-next.y)
      walk(grid,p,yaw,1,0,length)
      assert(distance(p,next)<.16, start.name+' → '+end.name+' '+JSON.stringify([p,next]))
      assert(grid.free(p.x,p.y))
    }
    assert(distance(p,end)<.16)
    count++
  }
}
console.log(count,'rutas transitables entre plazas')
for(const angle of [0,.5,-1,Math.PI,Math.PI/2,-Math.PI/2]){
  for(const pitch of [-.22,.092]){
    const axis=new Vector3(1,0,0).applyEuler(new Euler(pitch,Math.PI+angle,0,'YXZ'))
    for(const sign of [-1,1]){
      const p={...plazas[0]}
      walk(grid,p,angle,0,sign,.1)
      assert(Math.abs(p.x-plazas[0].x-.1*axis.x*sign)<1e-5)
      assert(Math.abs(p.y-plazas[0].y+.1*axis.z*sign)<1e-5)
    }
  }
}
const p={...plazas[0]}
assert(Math.abs(walk(grid,p,0,1,1,.25)-.25)<1e-5)
const wall={...plazas[0]}
walk(grid,wall,0,1,0,100)
assert(grid.free(wall.x,wall.y)&&wall.y>-20&&wall.y<-2)
assert.equal(walk(grid,wall,0,1,0,.4),0)
console.log('A y D, direcciones diagonales y colisión frontal OK')
