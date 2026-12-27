"""Adapt the original plan to the measured rise without altering the .blend."""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy,json,base64,zlib
from pathlib import Path
here=Path(__file__).resolve().parents[1]
geo=here/'geodatos'
metrics=json.loads((geo/'volumenes.json').read_text())
dem=np.fromfile(here/'modelos/relieve.bin','<f4').reshape(251,251)
grid=zlib.decompress(base64.b64decode(bpy.data.texts['Mapa'].as_string()))
def sample(xy):
    q=np.clip((xy+250)*.5,0,249.99998)
    cell=q.astype(int)
    i,j=cell[...,0],cell[...,1]
    dx,dy=q[...,0]-i,q[...,1]-j
    return ((1-dx)*(1-dy)*dem[j,i]+dx*(1-dy)*dem[j,i+1]+(1-dx)*dy*dem[j+1,i]+dx*dy*dem[j+1,i+1])
def rgb(name):return bpy.data.materials[name].diffuse_color[:3]
def terrain():
    with np.load(geo/'firme.npz') as data:
        for name,xy in data.items():
            z=sample(xy)+(.018 if name=='Junta' else .008)
            p=np.concatenate([xy,z[:,:,None]],-1).astype('f')
            yield p,np.broadcast_to(rgb(name),(len(p),3))
def street(v):
    return abs(v.x)<248 and abs(v.y)<248 and grid[(1000+round(v.y*4))*2001+1000+round(v.x*4)]
facade_counts={}
def panels(ob,m,xyz,info):
    # Only for plain massing, never replace the landmark or hand-modelled fronts.
    # Check every opening against this building, including stepped roof levels.
    tree=BVHTree.FromPolygons(xyz.tolist(),[t.vertices[:] for t in m.loop_triangles],all_triangles=True)
    sections=[]
    colors=[]
    levels=info['plantas_utilizadas'] or max(1,round(info['altura']/3.25))
    height=info['altura']/levels
    up=Vector((0,0,1))
    frame,glass,wood=map(rgb,['Marco','Vidrio','Madera'])
    def panel(z,w,h,d,c):
        mid=base+normal*d+up*z
        u=axis*w*.5;v=up*h*.5
        a,b,d,e=mid-u-v,mid+u-v,mid+u+v,mid-u+v
        sections.extend([[a,b,d],[a,d,e]])
        colors.extend([c,c])
    for edge in m.edges:
        a,b=(Vector(xyz[i]) for i in edge.vertices)
        if max(abs(a.z),abs(b.z))>.15 or (b-a).length<2.8:continue
        axis=(b-a).normalized()
        count=max(1,round((b-a).length/3.25))
        for j in range(count):
            base=a.lerp(b,(j+.5)/count)
            normal=axis.cross(up)
            if not street(base+normal*.8):
                normal=-normal
                if not street(base+normal*.8):continue
            for k in range(levels):
                door=not k and j==count//2
                h=min(2.48,height-.19) if door else min(1.6,height*.54)
                z=h*.5+.035 if door else (k+.52)*height
                if any(tree.find_nearest(base+axis*u+up*v,.08)[0] is None
                       for u in (-.58,.58) for v in (z-h*.5,z+h*.5+.08)):continue
                panel(z,1.37,h+.17,.03,frame)
                panel(z,1.17,h,.061,wood if door else glass)
                if not door:
                    panel(z,.05,h,.078,frame)
                    panel(z-h*.5,1.47,.125,.11,frame)
    if sections:
        facade_counts[ob.name]=info['plantas_utilizadas']
        return np.array(sections,'f'),np.array(colors)
def conform(p,ob,group,info):
    foot=sample(p[:,:,:2])
    if ob.name.startswith('Pavimento'):
        # The large backing rectangle is already included in the road grid.
        p[:,:,2]+=foot
    elif group=='05' or ob.name.startswith(('Monument','Farola')):
        p[:,:,2]+=float(sample(np.array(ob.location[:2])))
    else:
        z=p[:,:,2]
        center=info['cota'] if info is not None else float(sample(np.array(ob.location[:2])))
        # Anchor the bottom to the street, keep roof ridges and cornices level.
        fac=np.clip(z/max(.1,ob.dimensions.z),0,1)
        if group=='01':fac=np.clip(z/6,0,1)
        p[:,:,2]+=foot*(1-fac)+fac*center
        if group in ('02','03') or ob.name.startswith('Edifici '):
            p[:,:,2]-=np.where(z-foot<.012,.36,0)
    return p

