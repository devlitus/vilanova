import {plazas,Streets,walk,distance,limit} from './ciudad.js'
import {makeView,heightAt} from './escena.js'
import {charts} from './mapa.js'
import {placeAt} from './callejero.js'

const $=id=>document.getElementById(id)
const icon=id=>'<svg aria-hidden="true"><use href="#i-'+id+'"/></svg>'
const binary=async text=>{
  const data=Uint8Array.from(atob(text),c=>c.charCodeAt(0))
  const stream=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))
  return new Response(stream).arrayBuffer()
}
async function main(){
  const [grid,city,actor,terrain]=await Promise.all(window.assets.map(binary))
  delete window.assets
  const streets=new Streets(grid)
  const world=$('world')
  const relief=new Float32Array(terrain)
  const view=await makeView(world,streets,[city,actor],relief)
  const paint=charts(streets)
  const state={first:false,run:false,fwd:0,side:0}
  const keys=new Set()
  const stick={x:0,y:0,id:null}
  const visited=new Set()
  let target=null,selected=0,route=null,preview=null,here=-2,snap=true,evening=false
  let drag=null,toastTimer,stepped=0,lastPaint=-1,dirty=true,lastFrame=0,settle=0
  const active=()=>document.querySelector('dialog[open]')
  function notify(text){
    clearTimeout(toastTimer)
    $('message').textContent=text
    $('message').classList.add('visible')
    toastTimer=setTimeout(()=>$('message').classList.remove('visible'),2300)
  }
  function stop(){
    keys.clear();drag=null
    stick.x=stick.y=0;stick.id=null
    $('joystick').firstElementChild.style.transform=''
  }
  function close(){
    active()?.close()
    stop();dirty=true
  }
  function open(id){
    close()
    $(id).showModal()
  }
  for(const d of document.querySelectorAll('dialog')){
    d.querySelector('.dismiss').onclick=close
    d.addEventListener('click',e=>{if(e.target===d)close()})
    d.addEventListener('close',()=>{stop();dirty=true})
  }
  function discover(){
    const label=placeAt(state.x,state.y)
    const i=plazas.findIndex(p=>p.name===label)
    if(i===here && $('where').textContent===label)return
    here=i
    $('where').textContent=label
    $('info').hidden=i<0
    if(i>=0)visited.add(i)
    $('where').dataset.place=i
  }
  function cancel(){
    route=target=null
    view.showPath(null)
    $('route').hidden=true
    dirty=true
  }
  function jump(id){
    close();cancel()
    const {x,y,a}=plazas[id]
    Object.assign(state,{x,y,yaw:a,pitch:id===0?.092:.035,fwd:0,side:0,run:false})
    snap=true
    discover()
    $('message').classList.remove('visible')
  }
  function guide(){
    if(target===null)return
    const p=plazas[target]
    if(distance(state,p)<3){
      notify('Has llegado · '+p.name)
      cancel()
      return
    }
    route=streets.route(state,p)
    if(!route){cancel();notify('Sin conexión a pie en el modelo');return}
    $('routeName').textContent=p.name
    $('meters').textContent=Math.round(route.length)+' m a pie'
    $('route').hidden=false
    view.showPath(route)
    stepped=0;dirty=true
  }
  function choose(i){
    selected=i
    preview=streets.route(state,plazas[i])
    for(const parent of [$('destinations'),$('pins')]){
      for(const [j,node] of [...parent.children].entries()){
        node.classList.toggle('selected',j===i)
        node.setAttribute('aria-pressed',j===i?'true':'false')
      }
    }
    $('selection').textContent=plazas[i].name
    const change=heightAt(relief,plazas[i].x,plazas[i].y)-heightAt(relief,state.x,state.y)
    const diff=change.toLocaleString('es-ES',{maximumFractionDigits:1,signDisplay:'exceptZero'})
    $('distance').textContent=!preview?'Sin ruta continua':preview.length<3?'Estás aquí':Math.round(preview.length)+' m a pie · '+diff+' m de desnivel'
    $('navigate').disabled=!preview||preview.length<3
    $('jump').innerHTML=preview?.length<3?'Volver al paseo':'Ir ahora'+icon('arrow')
    paint(state,preview,false)
  }
  function map(){
    if($('atlas').open){close();return}
    $('destinations').replaceChildren()
    $('pins').replaceChildren()
    $('progress').textContent=visited.size+' de 6 plazas visitadas en este paseo'
    for(const [i,p] of plazas.entries()){
      const btn=document.createElement('button')
      btn.innerHTML='<b>'+(i+1)+'</b>'+p.name+(visited.has(i)?icon('check'):'')
      btn.setAttribute('aria-label',p.name+(visited.has(i)?', visitada':''))
      const pin=document.createElement('button')
      pin.textContent=i+1
      pin.title=p.name;pin.setAttribute('aria-label',p.name)
      pin.className='marker'
      pin.style.left=(50+p.x/5)+'%'
      pin.style.top=Math.max(4,50-p.y/5)+'%'
      pin.onclick=btn.onclick=()=>choose(i)
      $('destinations').append(btn);$('pins').append(pin)
    }
    // A suggested, unvisited destination makes a route immediately available.
    const suggested=plazas.map((p,i)=>({i,d:distance(p,state)})).filter(({i})=>!visited.has(i)).sort((a,b)=>a.d-b.d)
    choose(target??suggested[0]?.i??(here+1)%6)
    open('atlas')
    $('destinations').children[selected].focus({preventScroll:true})
  }
  function info(){
    if(here<0){notify('Acércate a una plaza para leer su historia');return}
    const p=plazas[here]
    $('titleDetail').textContent=p.name
    $('detailNumber').textContent='Plaza 0'+(here+1)+'   /   06'
    $('history').textContent=p.text
    $('source').href=p.source
    open('detail')
  }
  function camera(){
    state.first=!state.first;snap=true
    $('camera').setAttribute('aria-pressed',String(state.first))
    notify(state.first?'Primera persona':'Tercera persona')
  }
  function light(){
    evening=!evening
    view.lighting(evening)
    $('day').innerHTML=icon(evening?'tarde':'sun')
    $('day').setAttribute('aria-pressed',String(evening))
    notify(evening?'Atardecer':'Luz de día')
    dirty=true
  }
  async function full(){
    try{
      if(document.fullscreenElement)await document.exitFullscreen()
      else await document.documentElement.requestFullscreen()
    }catch{notify('Pantalla completa no disponible')}
  }
  document.addEventListener('fullscreenchange',()=>{$('full').innerHTML=icon(document.fullscreenElement?'min':'max')})
  if(!document.fullscreenEnabled)$('full').hidden=true
  $('info').onclick=info
  $('openMap').onclick=$('other').onclick=$('radar').onclick=map
  $('camera').onclick=camera
  $('day').onclick=light
  $('help').onclick=$('sources').onclick=()=>open('guide')
  $('full').onclick=full
  $('cancel').onclick=cancel
  $('navigate').onclick=()=>{
    target=selected;close();guide()
    if(!route)return
    const next=route.corners.find(p=>distance(state,p)>1)||plazas[target]
    state.yaw=Math.atan2(next.x-state.x,state.y-next.y)
    state.pitch=state.first?-.25:-.23
    snap=true
    notify('Sigue los círculos dorados')
  }
  $('jump').onclick=()=>preview?.length<3?close():jump(selected)
  const shortcuts={KeyV:camera,KeyM:map,KeyL:light,KeyF:full,KeyI:info,KeyH:$('help').onclick}
  window.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey)return
    const num=/^(Digit|Numpad)[1-6]$/.test(e.code)?Number(e.code.slice(-1))-1:-1
    if(active()){
      if(e.repeat)return
      if(e.code==='Escape'){e.preventDefault();close()}
      else if($('atlas').open&&e.code==='KeyM')close()
      else if($('atlas').open&&num>=0)choose(num)
      return
    }
    if(e.code.startsWith('Arrow'))e.preventDefault()
    if(e.repeat)return
    if(shortcuts[e.code])shortcuts[e.code]()
    else if(num>=0)jump(num)
    else if(e.code==='Escape')cancel()
    else keys.add(e.code)
  })
  window.addEventListener('keyup',e=>keys.delete(e.code))
  window.addEventListener('blur',stop)
  document.addEventListener('visibilitychange',()=>{stop();lastFrame=0})
  function rotate(dx,dy){
    state.yaw-=dx
    state.pitch=limit(state.pitch-dy,-.94,1.08)
    dirty=true
  }
  world.oncontextmenu=e=>e.preventDefault()
  world.onpointerdown=e=>{
    if(active()||drag)return
    world.setPointerCapture(e.pointerId)
    drag={id:e.pointerId,x:e.clientX,y:e.clientY}
    $('touchTip').hidden=true
  }
  world.onpointermove=e=>{
    if(!drag||drag.id!==e.pointerId)return
    const k=e.pointerType==='touch'?.006:.004
    rotate((e.clientX-drag.x)*k,(e.clientY-drag.y)*k)
    drag.x=e.clientX;drag.y=e.clientY
  }
  world.onlostpointercapture=()=>drag=null
  const joy=$('joystick')
  joy.onpointerdown=e=>{
    joy.setPointerCapture(e.pointerId);stick.id=e.pointerId
    joy.onpointermove(e)
  }
  joy.onpointermove=e=>{
    if(stick.id!==e.pointerId)return
    const b=joy.getBoundingClientRect()
    const dx=e.clientX-b.left-b.width/2,dy=e.clientY-b.top-b.height/2
    const k=Math.max(42,Math.hypot(dx,dy))
    stick.x=dx/k;stick.y=-dy/k
    joy.firstElementChild.style.transform='translate('+stick.x*34+'px,'+(-stick.y*34)+'px)'
  }
  joy.onlostpointercapture=()=>{stick.id=null;stick.x=stick.y=0;joy.firstElementChild.style.transform=''}
  const pressed=(a,b)=>Number(keys.has(a))-Number(keys.has(b))
  function update(now){
    const dt=lastFrame?Math.min(.1,(now-lastFrame)/1000):0
    lastFrame=now
    // Let the GPU rest once the walk cycle and camera have settled.
    const moving=keys.size>0||stick.id!==null
    if(dirty||snap||(!active()&&(moving||now<settle))){
      if(moving||dirty||snap)settle=now+800
      const x=pressed('ArrowRight','ArrowLeft'),y=pressed('ArrowDown','ArrowUp')
      if(x||y)rotate(x*dt*1.95,y*dt*1.2)
      state.fwd=pressed('KeyW','KeyS')+stick.y
      state.side=pressed('KeyD','KeyA')+stick.x
      state.run=keys.has('ShiftLeft')||keys.has('ShiftRight')||Math.hypot(stick.x,stick.y)>.94
      const moved=walk(streets,state,state.yaw,state.fwd,state.side,dt*(state.run?5.3:1.95))
      if(moved>0){
        discover()
        stepped+=moved
        if(target!==null&&stepped>.6)guide()
      }
      view.draw(state,dt,moved,snap)
      if(snap||dirty||now-lastPaint>50){
        paint(state,route)
        lastPaint=now
      }
      dirty=snap=false
    }
    requestAnimationFrame(update)
  }
  window.addEventListener('resize',()=>dirty=true)
  jump(0)
  update(performance.now())
  $('loading').hidden=true
  $('hud').hidden=false
}
main().catch(e=>{
  console.error(e)
  $('status').textContent='No se ha podido abrir la escena. Usa un navegador actualizado con WebGL 2 y aceleración gráfica. '+e.message
})
