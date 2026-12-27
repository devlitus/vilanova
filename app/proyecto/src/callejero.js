import streets from '../modelos/calles.json' with {type:'json'}
import areas from '../modelos/plazas.json' with {type:'json'}
export const benches=streets.benches
// OSM 1134704908 and 4281971690. These identify the feature area,
// not the surveyed centres or radii of the plinths.
export const fonts=[[82.84,83.43,1.58],[81.75,-115.04,1.97]]
// Interpreted canopy centres from the ICGC ortho, not a trunk inventory.
export const shadeTrees=[[84.5,87.6,5.25],[76.2,-108.2,5.35],[85.8,-106.5,5.8],[77.4,-114.5,4.4],[85.2,-134.6,5.15]]
function contains(ring,x,y){
  let inside=false
  for(let i=1;i<ring.length;i++){
    const [xa,ya]=ring[i-1],[xb,yb]=ring[i]
    if((ya>y)!==(yb>y) && x<(xb-xa)*(y-ya)/(yb-ya)+xa)inside=!inside
  }
  return inside
}
const zones=Object.entries(areas)
const edges=streets.paths.flatMap(([name,pts])=>pts.slice(1).map(([x,y],j)=>{
  const [a,b]=pts[j],u=x-a,v=y-b
  return {name,a,b,u,v,dd:u*u+v*v||1}
}))
export function placeAt(x,y){
  for(const [name,rings] of zones) if(rings.some(r=>contains(r,x,y)))return name
  let label='Centro de Vilanova',best=36
  for(const {a,b,u,v,name,dd} of edges){
    const t=Math.min(1,Math.max(0,((x-a)*u+(y-b)*v)/dd))
    const d=(a+t*u-x)**2+(b+t*v-y)**2
    if(d<best){best=d;label=name}
  }
  return label
}
export function addObstacles(binary){
  const block=(x,y,r,predicate)=>{
    for(let i=Math.floor((x-r)*4);i<=Math.ceil((x+r)*4);i++)
      for(let j=Math.floor((y-r)*4);j<=Math.ceil((y+r)*4);j++)
        if(predicate(i/4-x,j/4-y))binary[(j+1000)*2001+i+1000]=0
  }
  for(const [x,y,a] of benches){
    const c=Math.cos(a),s=Math.sin(a)
    block(x,y,1.6,(u,v)=>Math.abs(u*c+v*s)<1.32&&Math.abs(v*c-u*s)<.62)
  }
  for(const [x,y,r] of fonts)block(x,y,r+.32,(u,v)=>u*u+v*v<(r+.32)**2)
  for(const [x,y] of shadeTrees)block(x,y,.75,(u,v)=>u*u+v*v<.45)
}
