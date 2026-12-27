import bpy,collections
s=bpy.context.scene
for c in bpy.data.collections:
 print(c.name,len(c.objects),[o.name for o in list(c.objects)[:4]])
for o in s.objects:
 if o.type=='MESH' and o.users_collection[0].name[:2] in ['01','07'] and (not o.name.startswith('Sphere') or o.parent.name.startswith('Brazo')):
  print(o.name,o.data.name,len(o.data.vertices),len(o.data.polygons),round(o.location.z,3),o.rotation_euler[:],o.scale[:])
print([(o.name, round(o.location.x),round(o.location.y)) for o in s.objects if o.users_collection[0].name[:2]=='05'])
print([o.name for o in s.objects if o.type=='MESH' and o.users_collection[0].name[:2]=='03' and not o.name.startswith('Edifici')][:60])
print(list(bpy.ops.export_scene.gltf.get_rna_type().properties.keys()))
