import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
import {direction,distance,limit} from './ciudad.js'
import {furniture} from './mobiliario.js'

const tau=2*Math.PI
const fade=(a,b,k,dt)=>T.MathUtils.damp(a,b,k,dt)
function skyDome(){
  const m=new T.ShaderMaterial({
    side:T.BackSide,depthWrite:false,
    uniforms:{horizon:{value:new T.Color()},zenith:{value:new T.Color()},sun:{value:new T.Vector3()}},
    vertexShader:`
      varying vec3 v;
      void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
    `,
    fragmentShader:`
      varying vec3 v;
      uniform vec3 horizon, zenith, sun;
      float hash(vec2 p){return fract(sin(dot(mod(p,1000.),vec2(127.1,311.7)))*4375.5453);}
      float noise(vec2 p){
        vec2 i=floor(p),u=fract(p);u=u*u*(3.-2.*u);
        return mix(mix(hash(i),hash(i+vec2(1.,0.)),u.x),
                   mix(hash(i+vec2(0.,1.)),hash(i+1.),u.x),u.y);
      }
      void main(){
        vec3 dir=normalize(v);
        float h=max(dir.y,.0);
        vec3 col=mix(horizon,zenith,pow(smoothstep(0.,.85,h),.37));
        vec2 uv=dir.xz/max(h,.06)*2.;
        float n=noise(uv)*.56+noise(uv*2.7)*.29+noise(uv*7.)*.15;
        col=mix(col,horizon*1.12,.62*smoothstep(.57,.84,n)*smoothstep(.0,.2,h));
        float a=max(dot(dir,sun),0.);
        col+=vec3(1.,.72,.39)*(.45*pow(a,9.)+pow(a,140.)+1.6*smoothstep(.9994,.9996,a));
        gl_FragColor=vec4(col,1.);
        #include <colorspace_fragment>
      }
    `
  })
  const sphere=new T.Mesh(new T.SphereGeometry(290,32,12),m)
  sphere.renderOrder=-10
  sphere.frustumCulled=false
  return sphere
}

function shadeTexture(grid){
  // Two box filters soften the contact shadow at the foot of the buildings.
  const n=2001
  const tmp=new Uint8Array(grid.length),pixels=new Uint8Array(grid.length)
  function blurLine(input,out,i,stride,r){
    let sum=0
    for(let k=0;k<r;k++)sum+=input[i+k*stride]
    for(let k=0;k<n;k++){
      if(k+r<n)sum+=input[i+(k+r)*stride]
      if(k>r)sum-=input[i+(k-r-1)*stride]
      out[i+k*stride]=Math.round(sum/(2*r+1))
    }
  }
  for(let i=0;i<grid.length;i++)pixels[i]=grid[i]*255
  for(const r of [2,4]){
    for(let j=0;j<n;j++)blurLine(pixels,tmp,n*j,1,r)
    for(let j=0;j<n;j++)blurLine(tmp,pixels,j,n,r)
  }
  const tex=new T.DataTexture(pixels,n,n,T.RedFormat)
  tex.magFilter=tex.minFilter=T.LinearFilter
  tex.needsUpdate=true
  return tex
}
function materialCity(streets){
  const m=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
  const shade=shadeTexture(streets.data)
  // Small-scale stucco, warm reflections on glazing, and contact darkening.
  m.onBeforeCompile=shader=>{
    shader.vertexShader='attribute float localZ;\nvarying vec3 cityPos;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>','#include <begin_vertex>\ncityPos=vec3(position.x,localZ,position.z);')
    shader.uniforms.streetShade={value:shade}
    shader.fragmentShader='varying vec3 cityPos;\nuniform sampler2D streetShade;\n'+shader.fragmentShader.replace(
      '#include <color_fragment>',`
      #include <color_fragment>
      float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
      diffuseColor.rgb*=.973+.054*grain;
      if(diffuseColor.b>diffuseColor.r*1.8 && diffuseColor.b<.19){
        float reflection=smoothstep(.25,.97,fract(cityPos.y/3.15));
        diffuseColor.rgb+=vec3(.032,.072,.089)*reflection;
      }
      float h=cityPos.y;
      if(h<.024 && diffuseColor.r>.4){
        vec2 st=mat2(.913,.408,-.408,.913)*cityPos.xz;
        st*=vec2(1.45,2.1);
        vec2 pixel=max(fwidth(st),vec2(.0001));
        st.x+=step(.5,fract(st.y*.5))*.5;
        vec2 seam=abs(fract(st+.5)-.5);
        float weight=1.-smoothstep(.06,.68,max(pixel.x,pixel.y));
        float joint=max(1.-smoothstep(.0,.017+pixel.x,seam.x),1.-smoothstep(.0,.017+pixel.y,seam.y));
        float tile=fract(52.982*fract(dot(floor(st),vec2(.06711056,.00583715))));
        diffuseColor.rgb*=.98+weight*(.11*(tile-.5)-.29*joint);
      }
      // Reconstruct the durable paving from the ICGC 2026 ortho.
      // Work in local metres. The long axis of the plaza runs ENE.
      vec2 uv=mat2(.9107,-.4136,.4136,.9107)*(vec2(cityPos.x,-cityPos.z)-vec2(-8.28,.83));
      vec2 q=abs(uv);
      if(h<.07 && q.x<30.48 && q.y<14.48){
        float px=max(.003,fwidth(uv.x)+fwidth(uv.y));
        vec3 ivory=vec3(.785,.731,.637);
        vec3 trim=vec3(.33,.277,.23);
        vec3 tile=vec3(.59,.514,.423);
        if(q.x<26.0 && q.y<9.36){
          vec2 st=uv/.985;
          vec2 unit=abs(fract(st)-.5);
          float w=mod(floor(st.x)+floor(st.y),2.);
          float square=max(unit.x,unit.y);
          float mark=(1.-smoothstep(.19-px*.35,.19+px*.35,square))*w;
          tile=mix(ivory,vec3(.093,.084,.085),mark);
          float oval=length(vec2((q.x-18.9)*1.57,q.y));
          if(oval<4.2)tile=ivory;
          if(abs(oval-4.2)<.085)tile=trim;
          float track=length(vec2(max(0.,q.x-7.),q.y));
          if(track<7.16)tile=ivory;
          if(track<3.86)tile=vec3(.48,.422,.351);
          if(max(q.x/7.,q.y/2.21)<1.)tile=ivory;
          if(length(vec2(q.x-7.,q.y))<3.1)tile=vec3(.61,.555,.46);
          float ring=min(length(vec2(q.x-12.14,q.y)),length(vec2(q.x,q.y-5.45)));
          if(abs(ring-1.6)<.12||abs(track-7.11)<.117||abs(track-3.85)<.09)tile=trim;
        }
        if(abs(q.y-9.36)<.12||abs(q.x-26.)<.12||abs(q.y-12.55)<.085)tile=trim;
        vec2 grout=abs(fract(uv/.493+.5)-.5);
        float seam=1.-smoothstep(.003,.017+px*.31,min(grout.x,grout.y));
        diffuseColor.rgb=tile*(.963+grain*.074-.24*seam);
      }
      vec2 ct=abs(mat2(.91,-.414,.414,.91)*(vec2(cityPos.x,-cityPos.z)-vec2(11.9,71.9)));
      if(h<.07 && max(ct.x,ct.y)<6.65){
        float d=max(ct.x,ct.y);
        diffuseColor.rgb=vec3(.8,.737,.615)*(.98+.04*grain);
        if(abs(d-6.38)<.15 || abs(d-4.42)<.085 || abs(d-2.6)<.065)diffuseColor.rgb*=.71;
      }
      if(h<.07){
        float ao=texture2D(streetShade,vec2(cityPos.x,-cityPos.z)/500.+.5).r;
        diffuseColor.rgb*=.51+.49*ao;
      }else{
        diffuseColor.rgb*=.69+.31*smoothstep(.08,1.6,h);
        if(diffuseColor.r>.31&&h<.57)diffuseColor.rgb*=.81;
      }
      `)
  }
  return m
}
function footShadow(){
  const c=document.createElement('canvas')
  c.width=c.height=128
  const ctx=c.getContext('2d')
  const grad=ctx.createRadialGradient(64,64,0,64,64,64)
  grad.addColorStop(0,'rgba(39,20,19,.67)');grad.addColorStop(.53,'rgba(39,20,19,.24)');grad.addColorStop(1,'rgba(39,20,19,0)')
  ctx.fillStyle=grad;ctx.fillRect(0,0,128,128)
  const shadow=new T.Mesh(new T.PlaneGeometry(1.05,.78),new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false}))
  shadow.rotation.x=-Math.PI/2
  return shadow
}
function finishAvatar(player){
  // Fit the garments around the pivots of the source puppet. The meshes in
  // the GLB stay editable in Blender, only their web silhouettes change.
  function shape(o,profile,depth){
    o.geometry=new T.LatheGeometry(profile.map(([r,y])=>new T.Vector2(r,y)),24)
    o.scale.set(1,1,depth)
  }
  function box(o,w,h,d,r){
    o.geometry=new RoundedBoxGeometry(w,h,d,4,r)
    o.scale.setScalar(1)
  }
  player.traverse(o=>{
    if(!o.isMesh)return
    o.castShadow=o.receiveShadow=true
    const name=o.material.name
    o.material=new T.MeshStandardMaterial({color:/^[\da-f]{6}$/i.test(name)?'#'+name:o.material.color,roughness:.79})
    if(o.parent.name.startsWith('Pierna')){
      shape(o,[[0,-.262],[.072,-.25],[.088,-.217],[.1,.05],[.107,.145],[.095,.203],[0,.205]],1.05)
    }else if(o.parent.name.startsWith('Rodilla')){
      if(name==='33516B'){
        shape(o,[[0,-.19],[.072,-.19],[.078,-.162],[.086,.034],[.085,.18],[.066,.212],[0,.212]],1.06)
        o.material.color.setHex(0x263e57)
      }else if(name==='F6E8D0')box(o,.168,.132,.276,.058)
      else box(o,.179,.061,.282,.028)
    }else if(o.parent.name.startsWith('Brazo')){
      if(name==='168785'){
        shape(o,[[0,-.16],[.084,-.16],[.088,-.15],[.086,.074],[.078,.124],[.059,.161],[.022,.18],[0,.181]],1.05)
      }else if(o.scale.y>.12)shape(o,[[0,-.16],[.042,-.13],[.059,.07],[.052,.15],[0,.166]],1)
    }else if(name==='168785'){
      shape(o,[[0,-.218],[.21,-.218],[.229,-.205],[.212,-.09],[.227,.153],[.216,.196],[.11,.26],[0,.26]],.72)
    }else if(name==='ED973A' && o.position.y<1.4){
      box(o,.326,.43,.185,.077)
      o.position.z=-.194
    }else if(name==='B6502D'){
      box(o,.263,.146,.1,.036)
      o.position.set(0,1.055,-.29)
    }else if(name==='ED973A'&&o.position.z===0){
      shape(o,[[0,-.027],[.174,-.027],[.177,-.009],[.16,.065],[.119,.096],[.045,.111],[0,.112]],1.06)
    }
  })
  function detail(geo,color,x,y,z){
    const o=new T.Mesh(geo,new T.MeshStandardMaterial({color,roughness:.8}))
    o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;player.add(o);return o
  }
  // Leather tabs, a map pocket and enamel compass badge on the backpack.
  detail(new RoundedBoxGeometry(.342,.13,.117,3,.038),0xffb538,0,1.301,-.25)
  detail(new T.CylinderGeometry(.17,.17,.023,24),0xe78624,0,1.73,0).scale.z=1.09
  detail(new T.CylinderGeometry(.027,.027,.02,16),0xb85b26,0,1.864,0)
  detail(new T.CylinderGeometry(.105,.154,.068,20),0x0d625e,0,1.421,0)
  detail(new RoundedBoxGeometry(.226,.014,.017,2,.005),0x783a21,0,1.081,-.342)
  for(const s of [-1,1]){
    detail(new T.BoxGeometry(.034,.1,.03),0x823c2a,s*.106,1.235,-.298)
    detail(new T.BoxGeometry(.042,.027,.033),0xffdb91,s*.106,1.216,-.301)
    const cuff=detail(new T.CylinderGeometry(.088,.088,.035,20),0x258f86,s*.03,-.302,0)
    player.getObjectByName('Brazo'+s).add(cuff)
    const ankle=detail(new T.CylinderGeometry(.079,.081,.05,20),0x42607a,0,-.34,0)
    player.getObjectByName('Rodilla'+s).add(ankle)
  }
  detail(new T.CircleGeometry(.043,24),0x164849,0,1.30,-.31).rotation.y=Math.PI
  detail(new T.CircleGeometry(.028,3,Math.PI/2),0xffebb2,0,1.30,-.312).rotation.y=Math.PI
  detail(new T.TorusGeometry(.05,.011,7,18,Math.PI),0x733c28,0,1.378,-.19)
}
function trailMesh(){
  const geom=new T.RingGeometry(.08,.174,24,3)
  geom.rotateX(-Math.PI/2)
  const color=[]
  for(let i=0;i<geom.attributes.position.count;i++){
    const radius=Math.hypot(geom.attributes.position.getX(i),geom.attributes.position.getZ(i))
    color.push(...new T.Color(radius<.09||radius>.16?0xa64a09:0xffdc48).toArray())
  }
  geom.setAttribute('color',new T.Float32BufferAttribute(color,3))
  const mesh=new T.InstancedMesh(geom,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide}),1000)
  mesh.count=0;mesh.frustumCulled=false
  return mesh
}
export function heightAt(terrain,x,y){
  const u=limit((x+250)/2,0,249.99999),v=limit((y+250)/2,0,249.99999)
  const i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,k=251*j+i
  return (terrain[k]*(1-a)+terrain[k+1]*a)*(1-b)+(terrain[k+251]*(1-a)+terrain[k+252]*a)*b
}
export async function makeView(canvas,streets,files,terrain){
  if(terrain.length!==251*251)throw Error('Malla de relieve incorrecta')
  const ground=(x,y)=>heightAt(terrain,x,y)
  const renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'})
  const scene=new T.Scene()
  const camera=new T.PerspectiveCamera(54,1,.12,330)
  const sky=skyDome()
  const hemi=new T.HemisphereLight()
  const light=new T.DirectionalLight()
  const trail=trailMesh()
  const contact=footShadow()
  const loader=new GLTFLoader()
  const [city,avatar]=await Promise.all(files.map(async file=>(await loader.parseAsync(file,'')).scene))
  const player=avatar.getObjectByName('Paseante')
  const mat=materialCity(streets)
  const blocks=[]
  city.traverse(o=>{
    if(!o.isMesh)return
    o.material=mat
    const points=o.geometry.attributes.position
    const localZ=new Float32Array(points.count)
    for(let i=0;i<points.count;i++){
      localZ[i]=points.getY(i)-ground(points.getX(i),-points.getZ(i))
    }
    o.geometry.setAttribute('localZ',new T.BufferAttribute(localZ,1))
    o.receiveShadow=true
    o.castShadow=o.name!=='Suelo'
    if(o.name.startsWith('Sector')){
      o.geometry.computeBoundingSphere()
      blocks.push(o)
    }
  })
  finishAvatar(player)
  const limbs=[1,-1].map(s=>({s,leg:player.getObjectByName('Pierna'+s),arm:player.getObjectByName('Brazo'+s),knee:player.getObjectByName('Rodilla'+s)}))
  scene.add(city,player,contact,sky,hemi,light,light.target,trail,furniture(ground))
  scene.fog=new T.Fog(0xffedcd,39,147)
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFSoftShadowMap
  light.castShadow=true
  const sh=light.shadow
  sh.mapSize.setScalar(innerWidth<740?1024:2048)
  Object.assign(sh.camera,{left:-37,right:37,top:37,bottom:-37,near:.3,far:170})
  sh.camera.updateProjectionMatrix()
  sh.bias=-.00014
  sh.normalBias=.027
  const sun=new T.Vector3()
  function lighting(evening){
    const u=sky.material.uniforms
    u.zenith.value.set(evening?0x766aa3:0x398bd3)
    u.horizon.value.set(evening?0xffba84:0xe9f9ff)
    hemi.color.set(evening?0xcbd1ff:0xf0f6ff)
    hemi.groundColor.set(evening?0xf69981:0xffdebf)
    hemi.intensity=evening?1.46:1.85
    light.color.set(evening?0xffa258:0xffeed1)
    light.intensity=evening?3.5:2.55
    sun.set(...(evening?[-.82,.38,.54]:[-.84,1,-.28])).normalize()
    u.sun.value.copy(sun)
    scene.fog.color.copy(u.horizon.value)
    sh.needsUpdate=true
  }
  lighting(false)
  function resize(){
    camera.aspect=innerWidth/innerHeight
    camera.fov=camera.aspect<.94?72:58
    camera.updateProjectionMatrix()
    renderer.setPixelRatio(Math.min(devicePixelRatio,1.65,Math.sqrt(2950000/(innerWidth*innerHeight))))
    renderer.setSize(innerWidth,innerHeight,false)
  }
  resize()
  window.addEventListener('resize',resize)
  let theta=0,phase=0,power=0,boom=4.4,age=0,shoulder=0
  const pos=new T.Vector3()
  function draw(state,dt,moved,snap){
    const {x,y,yaw,pitch,first,run,fwd,side}=state
    age+=dt
    const moving=moved>1e-5
    power=fade(power,moving?1:0,13,dt)
    phase=(phase+moved*(run?2.45:4.15))%tau
    const stride=Math.sin(phase)*power
    const face=yaw-(moving?Math.atan2(side,fwd):0)
    const turn=Math.atan2(Math.sin(face-theta),Math.cos(face-theta))
    theta=snap?yaw:fade(theta,theta+turn,14,dt)
    player.rotation.y=theta
    const rise=ground(x,y)
    player.position.set(x,rise+.039+.044*Math.abs(stride)+.003*Math.sin(age*3),-y)
    for(const {s,leg,arm,knee} of limbs){
      leg.rotation.x=s*stride*(run?.79:.49)
      arm.rotation.x=-s*stride*(run?.83:.51)
      knee.rotation.x=(run?1.04:.56)*power*Math.max(0,-s*Math.cos(phase))
    }
    contact.position.set(x,rise+.06,-y)
    contact.rotation.z=theta
    camera.rotation.set(pitch,Math.PI+yaw,0,'YXZ')
    const back=pos.set(0,0,1).applyQuaternion(camera.quaternion)
    // On a guided walk, keep the line of markers visible beside the avatar.
    const lateral=trail.count>0?.21:0
    shoulder=snap?lateral:fade(shoulder,lateral,9,dt)
    back.x-=shoulder*Math.cos(yaw)
    back.z+=shoulder*Math.sin(yaw)
    const targetHeight=first?1.635:1.59
    let range=0
    if(!first){
      const max=camera.aspect<.95?4.1:5.15
      for(let d=.075;d<max;d+=.075){
        const px=x+d*back.x,py=y-d*back.z
        if(!streets.free(px,py) || rise+targetHeight+d*back.y<ground(px,py)+.28)break
        range=d
      }
      range=Math.max(0,range-.13)
      boom=(snap||range<boom)?range:fade(boom,range,9,dt)
    }
    const show=!first&&boom>.95
    player.visible=show
    contact.visible=show
    camera.position.set(x,rise+(show?targetHeight:1.635),-y)
    if(show)camera.position.addScaledVector(back,boom)
    sky.position.copy(camera.position)
    // Keep the sun's shadow grid still while walking inside one small cell.
    light.target.position.set(Math.round(x/10)*10,0,Math.round(-y/10)*10)
    light.position.copy(light.target.position).addScaledVector(sun,85)
    for(const b of blocks){
      const {center,radius}=b.geometry.boundingSphere
      b.visible=(center.x-x)**2+(center.z+y)**2<(radius+145)**2
    }
    renderer.render(scene,camera)
  }
  function showPath(route){
    const mm=new T.Matrix4()
    let count=0,along=.78
    const corners=route?.corners||[]
    for(let i=1;i<corners.length;i++){
      const a=corners[i-1],b=corners[i],len=distance(a,b)
      while(along<len&&count<1000){
        const f=along/len
        const x=a.x+(b.x-a.x)*f,y=a.y+(b.y-a.y)*f
        mm.makeTranslation(x,ground(x,y)+.081,-y)
        trail.setMatrixAt(count++,mm)
        along+=.96
      }
      along-=len
    }
    trail.count=count;trail.instanceMatrix.needsUpdate=true
  }
  return {draw,lighting,showPath}
}
