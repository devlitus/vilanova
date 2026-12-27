import bpy,collections
for o in bpy.context.scene.objects:
 if o.type!='MESH': continue
 if o.users_collection[0].name[:2] in ('04','05') or o.name in ('Pavimento · losas y cenefas','Edifici w598999866','Parròquia de Sant Antoni Abat','Ventanas y puertas genéricas'):
  m=o.data
  print(o.name,tuple(round(x,2) for x in o.location),tuple(round(x,2) for x in o.dimensions),[a.name for a in m.materials],collections.Counter(round(v.co.z,3) for v in m.vertices).most_common(8))
