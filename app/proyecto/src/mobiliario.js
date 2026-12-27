import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {benches,fonts,shadeTrees} from './callejero.js'

// Adaptations based on the municipal directory and the MNACTEC catalogue.
// The footprints and the decorative forms are approximate. Units are metres.
export function furniture(ground){
  const scene=new T.Group()
  let pieces=[],center=new T.Vector3(),heading=0
  const stone=0xc6b297,light=0xe0ceb2,shadow=0x9b8270,metal=0x313d3b,wood=0x895335
  function at(x,y,a=0){
    center.set(x,ground(x,y)+.028,-y);heading=a;pieces=[]
  }
  function add(raw,c,x,y,z,rot=0,tilt=0){
    const g=raw.index?raw.toNonIndexed():raw
    g.deleteAttribute('uv')
    g.rotateX(tilt).rotateY(rot).translate(x,y,z).rotateY(heading)
    const col=new T.Color(c), v=new Float32Array(g.attributes.position.count*3)
    for(let i=0;i<v.length;i+=3)col.toArray(v,i)
    g.setAttribute('color',new T.BufferAttribute(v,3))
    pieces.push(g)
  }
  function finish(){
    const obj=new T.Mesh(mergeGeometries(pieces),new T.MeshLambertMaterial({vertexColors:true}))
    obj.position.copy(center);obj.castShadow=obj.receiveShadow=true;scene.add(obj)
  }
  const box=(w,h,d,col,x,y,z,r=0)=>add(new T.BoxGeometry(w,h,d),col,x,y,z,r)
  const drum=(base,top,h,y,col,sides=32,x=0,z=0,r=0)=>add(new T.CylinderGeometry(top,base,h,sides),col,x,y,z,r)
  const bead=(w,h,d,col,x,y,z,r=0)=>add(new T.SphereGeometry(1,14,9).scale(w,h,d),col,x,y,z,r)
  for(const [x,y,a,south] of benches){
    at(x,y,a+Math.PI*south)
    for(const s of [-1,1]){
      box(.085,.49,.5,metal,s*.72,.211,0)
      box(.075,.51,.065,metal,s*.72,.666,.24)
    }
    for(let i=-2;i<=2;i++)box(2,.048,.095,wood,0,.456,i*.108)
    for(let i=0;i<3;i++)box(2,.10,.045,wood,0,.615+.119*i,.213)
    finish()
  }
  for(const [x,y,r] of fonts){
    const miro=r<1.7,n=miro?8:3
    at(x,y,miro?.37:0)
    drum(r,r,.16,.045,shadow,40)
    drum(r-.16,r-.17,.13,.187,light,40)
    drum(1.02,.96,.58,.54,stone,n)
    drum(1.04,1.04,.115,.85,light,n)
    drum(.92,.77,.94,1.34,stone,n)
    drum(.91,.91,.145,1.82,light,n)
    drum(.89,.82,.16,1.97,shadow,n)
    const sides=miro?4:3
    for(let i=0;i<sides;i++){
      const a=2*Math.PI*i/sides+Math.PI/n
      const u=Math.sin(a),v=Math.cos(a),q=miro?1.06:.83,t=miro?.78:.44
      drum(.19,.34,.44,.47,stone,16,q*u,q*v)
      drum(.37,.37,.09,.718,light,24,q*u,q*v)
      drum(.303,.303,.015,.767,0x4a645e,24,q*u,q*v)
      bead(.185,.222,.102,light,t*u,1.27,t*v,a)
      box(.063,.07,.29,metal,(t+.117)*u,1.218,(t+.117)*v,a)
      drum(.041,.041,.09,1.18,metal,12,(t+.24)*u,(t+.24)*v)
    }
    if(miro){
      drum(.78,.74,1.14,2.54,stone,8)
      for(let i=0;i<4;i++){
        const a=i*Math.PI/2+Math.PI/8
        bead(.22,.285,.07,shadow,.715*Math.sin(a),2.56,.715*Math.cos(a),a)
      }
      drum(.79,.96,.18,3.15,light,8)
      drum(.95,.95,.12,3.30,shadow,8)
      drum(.94,.09,.54,3.625,stone,8)
      bead(.102,.15,.102,light,0,3.952,0)
    }else{
      drum(.77,.54,2.57,3.3,stone,3)
      drum(.57,.74,.28,4.675,light,3)
      drum(.73,.73,.11,4.87,shadow,3)
      drum(.39,.23,.69,5.25,stone,8)
      bead(.265,.28,.26,light,0,5.66,0)
      for(const s of [-1,1]){
        add(new T.SphereGeometry(1,12,8).scale(.12,.39,.1).rotateZ(-s*.76),stone,.36*s,5.82,0)
      }
    }
    finish()
  }
  let seed=217
  function rand(){seed=seed*16807%2147483647;return seed/2147483647}
  for(const [x,y,size] of shadeTrees){
    at(x,y)
    drum(.32,.23,5.8,2.82,0x785641,10)
    for(let i=0;i<35;i++){
      const a=i*2.39996,u=Math.sin(a),v=Math.cos(a)
      const k=size*(.35+.37*rand()),w=size*(.27+.14*rand())
      if(i<6){
        const branch=new T.CylinderGeometry(.076,.175,3.8,8)
        add(branch,0x735940,1.1*u,4.45,1.1*v,a,.6)
      }
      add(new T.IcosahedronGeometry(w,1),[0x507039,0x648345,0x395c33,0x748f48][i%4],k*u,5.5+rand()*2.2,k*v,a)
    }
    add(new T.IcosahedronGeometry(size*.65,2),0x597844,0,7.36,0)
    finish()
  }
  return scene
}
