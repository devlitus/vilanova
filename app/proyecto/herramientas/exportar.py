"""Run with Blender -b 'Vilanova - Paseo.blend' -P herramientas/exportar.py.
Read-only for the Blender scene. Coordinates in GLB are east, up, -north.
"""
import base64, json, struct, zlib
from pathlib import Path
import bpy
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import adaptar as geo

OUT=Path(__file__).resolve().parents[1]/'modelos'
OUT.mkdir(exist_ok=True)
s=bpy.context.scene
player=bpy.data.objects['Paseante']
actors={player,*player.children_recursive}
dg=bpy.context.evaluated_depsgraph_get()
credit='ICGC (CC BY 4.0) · Dirección General del Catastro (Ministerio de Hacienda) · © OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright'
# Batch triangles with material colour per vertex, keeping the plaza and
# the map floor separate. A 50 m cell is a single draw call.
batches={}
tree_positions=[]
batches['Suelo']=list(geo.terrain())
def crown(origin):
    # Keep the original trunk and height, replace stacked cylinders with
    # clusters of faceted leaves. These make the street trees legible up close.
    from math import sin,cos,pi
    rng=np.random.default_rng(int(abs(origin.x*100+origin.y*1000)))
    polys=[]
    palette=[]
    for k in range(24):
        a=k*2.39996
        r=1.38 if k<14 else .87 if k<21 else .3
        h=4.14+.52*sin(2.37*k) if k<14 else 5.2+.49*sin(k) if k<21 else 5.72
        center=np.array([origin.x+r*cos(a),origin.y+r*sin(a),h])
        tint=np.array([.093,.218,.048])*(.72+(h-3.5)*.24)*rng.uniform(.8,1.3)
        rows=[]
        for i in range(5):
            lat=pi*(i/4-.5)
            row=[]
            for j in range(7):
                lon=j*2*pi/7+a+i*.26
                q=np.array([cos(lon)*cos(lat),sin(lon)*cos(lat),sin(lat)*1.1])
                row.append(center+q*(rng.uniform(.84,1.1) if i not in (0,4) else 1))
            rows.append(row)
        for lo,hi in zip(rows,rows[1:]):
            for j in range(7):
                polys.extend([[lo[j-1],lo[j],hi[j]],[lo[j-1],hi[j],hi[j-1]]])
                palette.extend([tint,tint])
    return np.array(polys,'f'),np.array(palette)

for ob in s.objects:
    if ob in actors or ob.type not in {'MESH','FONT'} or ob.hide_render: continue
    group=ob.users_collection[0].name[:2]
    if group in ('04','08') or ob.name.startswith('Plaça de la Vila'): continue
    info=geo.metrics.get(ob.name)
    obj=ob.evaluated_get(dg)
    m=obj.to_mesh()
    m.calc_loop_triangles()
    count=len(m.loop_triangles)
    if not count:
        obj.to_mesh_clear()
        continue
    verts=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',verts)
    mat=np.array(obj.matrix_world,'f')
    v=verts.reshape(-1,3)@mat[:3,:3].T + mat[:3,3]
    idx=np.empty(count*3,'i')
    m.loop_triangles.foreach_get('vertices',idx)
    if info:v[:,2]*=info['altura']/info['original']
    p=v[idx].reshape(-1,3,3)
    ids=np.empty(count,'i')
    m.loop_triangles.foreach_get('material_index',ids)
    palette=np.array([list(t.diffuse_color[:3]) if t else [.6]*3 for t in m.materials] or [[.6]*3])
    col=palette[ids]
    if group=='05':
        tree_positions.append([round(obj.location.x,2),round(obj.location.y,2)])
        if ob.name.startswith('Árbol') and obj.location.x<-150:
            # The 2026 ortho shows palms along the perimeter of Les Neus.
            palm=bpy.data.objects['Palmera.003']
            pm=palm.data
            pm.calc_loop_triangles()
            pv=np.array([palm.matrix_world@w.co-palm.location for w in pm.vertices],'f')
            pv[:,2]*=.84
            pv+=np.array(obj.location)
            p=pv[np.array([t.vertices[:] for t in pm.loop_triangles])]
            cp=np.array([list(t.diffuse_color[:3]) for t in pm.materials])
            col=cp[[t.material_index for t in pm.loop_triangles]]
        elif ob.name.startswith('Árbol') and len(palette)==2:
            leaves,greens=crown(obj.location)
            p=np.concatenate([p[ids==0],leaves])
            col=np.concatenate([col[ids==0],greens])
    if group=='03' and ob.name.startswith('Edifici ') and info:
        extra=geo.panels(ob,m,v,info)
        if extra is not None:
            p=np.concatenate([p,extra[0]])
            col=np.concatenate([col,extra[1]])
    if ob.name.startswith('Pavimento'):
        keep=np.ptp(p[:,:,0],axis=1)<5
        p=p[keep]
        col=col[keep]
    p=geo.conform(p,ob,group,info)
    if ob.name.startswith('Pavimento'):
        batches.setdefault('Suelo',[]).append((p,col))
    elif group=='01':
        batches.setdefault('Plaza',[]).append((p,col))
    else:
        cells=np.floor((p[:,:,:2].mean(axis=1)+25)/50).astype(int)
        code=cells[:,0]*100+cells[:,1]
        for c in np.unique(code):
            mask=code==c
            x,y=cells[np.argmax(mask)]
            batches.setdefault(f'Sector_{x}_{y}',[]).append((p[mask],col[mask]))
    obj.to_mesh_clear()

(geo.geo/'fachadas.json').write_text(json.dumps(geo.facade_counts),encoding='utf8')
print('Panels on',len(geo.facade_counts),'buildings. Floors from Catastro on',sum(bool(v) for v in geo.facade_counts.values()))
doc=dict(asset=dict(version='2.0',generator='Vilanova · Blender',copyright=credit),
         scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],
         materials=[dict(name='Cal y terracota',doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1))])
data=bytearray()
def accessor(a,kind,ctype):
    data.extend(bytes(-len(data)%4))
    view=dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes,target=34962)
    acc=dict(bufferView=len(doc['bufferViews']),count=len(a),componentType=ctype,type=kind)
    if ctype==5126:
        acc.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
    else: acc['normalized']=True
    doc['bufferViews'].append(view)
    doc['accessors'].append(acc)
    data.extend(a.tobytes())
    return len(doc['accessors'])-1
for name,parts in sorted(batches.items()):
    pos,colour=map(np.concatenate,zip(*parts))
    pos=pos[:,:,[0,2,1]]
    pos[:,:,2]*=-1
    norm=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0])
    length=np.linalg.norm(norm,axis=1)
    valid=length>1e-9
    pos=pos[valid].reshape(-1,3)
    if not len(pos):continue
    norm=norm[valid]/length[valid,None]
    norm=np.round(norm*127).astype('i1')
    rgb=np.round(255*colour[valid].clip(0,1)).astype('u1')
    attr=dict(POSITION=accessor(pos.astype('<f4'),'VEC3',5126),
              NORMAL=accessor(np.repeat(norm,3,axis=0).astype('<f4')/127,'VEC3',5126),
              COLOR_0=accessor(np.repeat(np.column_stack([rgb,np.full(len(rgb),255,'u1')]),3,axis=0),'VEC4',5121))
    doc['scenes'][0]['nodes'].append(len(doc['nodes']))
    doc['nodes'].append(dict(name=name,mesh=len(doc['meshes'])))
    doc['meshes'].append(dict(name=name,primitives=[dict(attributes=attr,material=0)]))
doc['buffers']=[dict(byteLength=len(data))]
j=json.dumps(doc,separators=(',',':')).encode()
j+=b' '*(-len(j)%4)
with (OUT/'centro.glb').open('wb') as f:
    f.write(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(data),len(j),0x4e4f534a))
    f.write(j)
    f.write(struct.pack('<I4s',len(data),b'BIN\0'))
    f.write(data)
print(len(batches),'meshes',len(data),'bytes',tree_positions)
g=zlib.decompress(base64.b64decode(bpy.data.texts['Mapa'].as_string()))
assert len(g)==2001*2001
(OUT/'paso.bin').write_bytes(g)
(OUT/'arboles.json').write_text(json.dumps(tree_positions))
bpy.ops.object.select_all(action='DESELECT')
for ob in actors:
    ob.hide_viewport=False
    ob.select_set(True)
bpy.context.view_layer.objects.active=player
player.location=(0,0,0)
player.rotation_euler=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(OUT/'paseante.glb'),export_format='GLB',use_selection=True,
    export_animations=False,export_texcoords=False,export_cameras=False,export_lights=False)
