import bpy
for o in bpy.context.scene.objects:
 if o.users_collection[0].name.startswith('01') or o.name in ['Edifici w598999866','Edifici w699119222','Base 500 m × 500 m','Plaça dels Cotxes']:
  print(o.name,*[tuple(round(x,2) for x in v) for v in [o.location,o.dimensions,o.bound_box[0]]],len(o.data.vertices),len(o.data.materials))
