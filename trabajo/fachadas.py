from mathutils import Vector
grid=Path('trabajo/walk.bin').read_bytes()
verts=[];faces=[];slots=[]
def street(v):
 return abs(v.x)<248 and abs(v.y)<248 and grid[(1000+round(v.y*4))*2001+1000+round(v.x*4)]
up=Vector((0,0,1))
def panel(z,w,h,depth,mat):
 center=mid+normal*depth+up*z
 a=axis*(w/2);b=up*(h/2)
 j=len(verts);verts.extend([center-a-b,center+a-b,center+a+b,center-a+b])
 faces.append((j,j+1,j+2,j+3));slots.append(mat)
for o in list(s.objects):
 if not o.name.startswith('Edifici ') or o.dimensions.z<3:continue
 vs=[o.matrix_world@v.co for v in o.data.vertices]
 for e in o.data.edges:
  a,b=[vs[i] for i in e.vertices]
  if max(abs(a.z),abs(b.z))>.25 or (b-a).length<2.8:continue
  axis=(b-a).normalized();normal=axis.cross(up)
  n=max(1,round((b-a).length/3.25))
  levels=max(1,round(o.dimensions.z/3.25))
  for j in range(n):
   mid=a.lerp(b,(j+.5)/n);mid.z=0
   if not street(mid+normal*.8):
    normal=-normal
    if not street(mid+normal*.8):continue
   for k in range(levels):
    door=not k and j==n//2
    z=1.27 if door else (k+.52)*o.dimensions.z/levels
    h=2.48 if door else 1.53
    panel(z,1.37,h+.18,.034,0);panel(z,1.17,h,.062,1 if door else 2)
    if not door:
     panel(z,.055,h,.08,0);panel(z-h*.5,1.48,.13,.105,0)
mesh=bpy.data.meshes.new('Huecos interpretativos')
mesh.from_pydata(verts,[],faces);mesh.update()
for m in ['Marco','Madera','Vidrio']:mesh.materials.append(bpy.data.materials[m])
mesh.polygons.foreach_set('material_index',slots)
col=bpy.data.collections.new('08 · Fachadas estimadas');s.collection.children.link(col)
col.objects.link(bpy.data.objects.new('Ventanas y puertas genéricas',mesh))
print(len(faces),'panels')
