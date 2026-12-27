import bpy,collections
s=bpy.context.scene
print(s.keys()[: ] if False else list(s.keys()),s.unit_settings.scale_length)
print(len(s.objects),collections.Counter(o.type for o in s.objects))
for o in list(s.objects)[:15]:print(o.name,o.location[:],o.dimensions[:],list(o.keys())[:5])
print([m.name for m in bpy.data.materials][:30])
print([i.name for i in bpy.data.images][:15])
