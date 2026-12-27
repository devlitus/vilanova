import bpy
for m in bpy.data.materials:
 print(m.name,tuple(round(x,2) for x in m.diffuse_color[:3]),tuple(round(x,2) for x in m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value[:3]) if m.node_tree and m.node_tree.nodes.get('Principled BSDF') else '')
