import bpy,collections
s=bpy.context.scene
print(dict(s.items()))
for c in bpy.data.collections:print(c.name,len(c.objects),[o.name for o in list(c.objects)[:3]])
for o in s.objects:
 if o.type=='FONT' or 'Ajuntament' in o.name:print(o.name,o.location[:],o.dimensions[:])
print(sum(len(m.polygons) for m in bpy.data.meshes))
