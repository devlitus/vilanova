import {plazas,direction} from './ciudad.js'
import trees from '../modelos/arboles.json'
import {shadeTrees,fonts} from './callejero.js'

function paper(streets){
  // Use the same grid as collision detection, with north at the top.
  const canvas=document.createElement('canvas')
  canvas.width=canvas.height=2001
  const g=canvas.getContext('2d')
  const im=g.createImageData(2001,2001)
  const data=im.data, grid=streets.data
  for(let y=0;y<2001;y++){
    for(let x=0;x<2001;x++){
      const src=(2000-y)*2001+x,dst=4*(y*2001+x)
      const open=grid[src],edge=!open&&(grid[src+3]||grid[src-3]||grid[src-6003]||grid[src+6003])
      data[dst]=open?220:edge?22:47
      data[dst+1]=open?219:edge?53:86
      data[dst+2]=open?192:edge?56:88
      data[dst+3]=255
    }
  }
  g.putImageData(im,0,0)
  for(const [x,y] of [...trees,...shadeTrees]){
    g.beginPath();g.arc(1000+x*4,1000-y*4,7,0,2*Math.PI)
    g.fillStyle='#73a484';g.fill()
  }
  for(const [x,y,r] of fonts){
    g.beginPath();g.arc(1000+x*4,1000-y*4,r*4,0,2*Math.PI)
    g.fillStyle='#457f94';g.fill()
  }
  return canvas
}

export function charts(streets){
  const base=paper(streets)
  const mini=document.querySelector('#mini')
  const big=document.querySelector('#big')
  function paint(p,route,small=true){
    const c=small?mini:big
    const g=c.getContext('2d'),n=c.width
    const meters=small?129:500
    const scale=n/meters, cx=small?p.x:0, cy=small?p.y:0
    const X=x=>n/2+(x-cx)*scale,Y=y=>n/2-(y-cy)*scale
    g.fillStyle='#203f43';g.fillRect(0,0,n,n)
    g.drawImage(base,X(-250),Y(250),scale*500,scale*500)
    if(route){
      g.lineJoin='round';g.lineCap='round'
      g.beginPath()
      for(const q of route.corners)g.lineTo(X(q.x),Y(q.y))
      g.strokeStyle='#584627';g.lineWidth=small?14:12;g.stroke()
      g.strokeStyle='#ffbc3d';g.lineWidth=small?9:7;g.stroke()
    }
    if(small){
      for(const [i,t] of plazas.entries()){
        const x=X(t.x),y=Y(t.y)
        if(Math.hypot(x-n/2,y-n/2)<43)continue
        g.beginPath();g.arc(x,y,21,0,Math.PI*2);g.fillStyle='#14373e';g.fill()
        g.strokeStyle='#fff4d5';g.lineWidth=3;g.stroke()
        g.textAlign='center';g.textBaseline='middle'
        g.font='bold 27px Segoe UI';g.fillStyle='#fff4d5';g.fillText(i+1,x,y)
      }
    }
    const d=direction(p.yaw)
    g.save()
    g.translate(X(p.x),Y(p.y))
    g.rotate(Math.atan2(d.x,d.y))
    const z=small?1:1.25
    g.scale(z,z)
    const grad=g.createRadialGradient(0,0,1,0,0,94)
    grad.addColorStop(0,'#ffb234e6');grad.addColorStop(1,'#ffb23400')
    g.fillStyle=grad;g.beginPath();g.moveTo(0,0);g.arc(0,0,94,-2.14,-1);g.fill()
    g.beginPath();g.moveTo(0,-29);g.lineTo(22,21);g.lineTo(0,12);g.lineTo(-22,21);g.closePath()
    g.lineJoin='round';g.strokeStyle='#17353a';g.lineWidth=11;g.stroke()
    g.strokeStyle='#fffdf0';g.lineWidth=5;g.stroke()
    g.fillStyle='#fa9223';g.fill()
    g.restore()
  }
  return paint
}
