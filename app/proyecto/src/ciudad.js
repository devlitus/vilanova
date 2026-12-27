// Coordinates are in metres, east / north, like the source .blend.
import {addObstacles} from './callejero.js'
const municipal = id => 'https://www.vilanova.cat/directori/detall?id='+id
export const plazas = [
  {name:'Plaça de la Vila', x:-3, y:9, a:.09, radius:22, source:municipal(36050),
   text:'Entre los soportales y las palmeras, el monumento a Tomàs Ventosa ocupa el centro de la plaza. Fíjate en cómo las hileras de arcos enmarcan el Ayuntamiento.'},
  {name:'Plaça dels Cotxes', x:12, y:71, a:1, radius:14, source:municipal(40574),
   text:'La escuela El Cim ocupa la antigua mansión de un indiano. Al otro lado de la plaza, otra de esas viviendas acogió la sede del Banc de Vilanova.'},
  {name:'Plaça de Miró de Montgròs', x:81, y:90, a:-.065, radius:14, source:municipal(36880),
   text:'La fuente octogonal de piedra de esta plaza recuerda la llegada del agua potable canalizada a la ciudad.'},
  {name:'Plaça de les Neus', x:-190, y:204, a:.41, radius:21, source:municipal(36990),
   text:'En lo alto de la Rambla, la plaza da a la fachada más reciente de Sant Antoni Abat. Bajo el pavimento se conserva un refugio de la Guerra Civil.'},
  {name:'Plaça de les Cols', x:-35, y:241, a:-.8, radius:14,
   source:'https://www.vilanova.cat/doc/doc_17123194.pdf#page=1',
   text:'En el siglo XIX el mercado se repartía entre varias plazas del casco antiguo. Aquí se vendían las verduras, mientras que el pescado se compraba en la Peixateria Vella.'},
  {name:'Plaça de Soler i Gustems', x:80, y:-126, a:Math.PI-.48, radius:22, source:municipal(40574),
   text:'También se conoce como la plaça dels Carros. Su fuente modernista está dedicada a Soler i Gustems, que da nombre a la plaza.'}
]
export const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
export const limit=(v,min,max)=>Math.max(min,Math.min(max,v))
export const direction=a=>({x:Math.sin(a),y:-Math.cos(a)})
export function walk(grid, p, yaw, forward, right, length) {
  const d=direction(yaw)
  const n=Math.max(1,Math.ceil(length/.08))
  const step=length/n/Math.max(1,Math.hypot(forward,right))
  const dx=(d.x*forward+d.y*right)*step, dy=(d.y*forward-d.x*right)*step
  const x=p.x,y=p.y
  for(let i=0;i<n;i++){
    if(grid.free(p.x+dx,p.y)) p.x+=dx
    if(grid.free(p.x,p.y+dy)) p.y+=dy
  }
  return Math.hypot(p.x-x,p.y-y)
}

const width=2001
const offset=(x,y)=>(1000+Math.round(y*4))*width+1000+Math.round(x*4)
const point=i=>({x:(i%width-1000)/4, y:(Math.floor(i/width)-1000)/4})
export class Streets {
  constructor(binary){
    this.data=new Uint8Array(binary)
    addObstacles(this.data)
    if(this.data.length!==width*width) throw Error('Tamaño de mapa incorrecto')
    this.parent=new Int32Array(width*width)
    this.queue=new Int32Array(width*width)
    for(const p of plazas) if(!this.free(p.x,p.y)) throw Error('Destino bloqueado: '+p.name)
  }
  free(x,y){
    return Math.abs(x)<248 && Math.abs(y)<248 && !!this.data[offset(x,y)]
  }
  // One reverse breadth-first search per destination. Successive turns reuse it.
  prepare(target){
    if(this.target===target) return
    this.target=target
    const {parent,queue,data}=this, dest=offset(target.x,target.y)
    parent.fill(0)
    parent[dest]=-1
    queue[0]=dest
    let size=1
    const dirs=[-1,1,width,-width]
    for(let i=0;i<size;i++){
      const src=queue[i]
      for(let j=0;j<4;j++){
        const next=src+dirs[j]
        if(!data[next] || parent[next]!==0) continue
        const x=next%width
        if(x<=8||x>=1992||next<9*width||next>=1992*width) continue
        parent[next]=src
        queue[size++]=next
      }
    }
  }
  clear(a,b){
    // Sample a swept band, not just the centre line. Each independent X/Y
    // movement step is <=8 cm, so a diagonal cannot catch a facade corner.
    const steps=Math.ceil(distance(a,b)*16)
    for(let i=1;i<=steps;i++){
      const u=i/steps
      const x=a.x+(b.x-a.x)*u,y=a.y+(b.y-a.y)*u,r=.107
      if(!this.free(x-r,y-r)||!this.free(x+r,y-r)||
         !this.free(x-r,y+r)||!this.free(x+r,y+r))return false
    }
    return true
  }
  route(start,target){
    this.prepare(target)
    let id=offset(start.x,start.y)
    if(!this.parent[id])return null
    const path=[{x:start.x,y:start.y}]
    while(this.parent[id]>0) {id=this.parent[id];path.push(point(id))}
    // Pull straight lines across plazas but never through an obstacle.
    const corners=[path[0]]
    let length=0
    for(let a=0;a<path.length-1;){
      let b=Math.min(path.length-1,a+240)
      while(b>a+1 && !this.clear(path[a],path[b])) b-=Math.max(1,Math.floor((b-a)/6))
      length+=distance(path[a],path[b])
      corners.push(path[b])
      a=b
    }
    return {corners,length}
  }
}
