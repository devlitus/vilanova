import bpy,json
walls=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH' or o.dimensions.z<.15 or o.name.startswith('Base'):continue
 vs=[o.matrix_world@v.co for v in o.data.vertices]
 for p in o.data.polygons:
  a=[vs[i] for i in p.vertices]
  for h in (.45,1.35):
   pts=[u.lerp(v,(h-u.z)/(v.z-u.z)) for u,v in zip(a,a[1:]+a[:1]) if (u.z<h)!=(v.z<h)]
   for u,v in zip(pts[::2],pts[1::2]):walls.append([u.x,u.y,v.x,v.y])
json.dump(walls,open('walls.json','w'))
print(len(walls))
