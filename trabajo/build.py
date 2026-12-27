import bpy,math,base64,zlib
from pathlib import Path
B=bpy.ops
s=bpy.context.scene
print(bpy.context.mode)
if bpy.context.mode!='OBJECT':B.object.mode_set(mode='OBJECT')
c=bpy.data.collections.new('07 · Paseo')
s.collection.children.link(c)
def joint(name,p,parent=None):
 o=bpy.data.objects.new(name,None);c.objects.link(o);o.parent=parent;o.location=p;o.empty_display_size=.04
 return o
def piece(parent,p,size,color):
 B.mesh.primitive_uv_sphere_add(segments=16,ring_count=10)
 o=bpy.context.object
 for col in list(o.users_collection):col.objects.unlink(o)
 c.objects.link(o);o.parent=parent;o.location=p;o.scale=size
 m=bpy.data.materials.get(color) or bpy.data.materials.new(color)
 m.diffuse_color=tuple((x/255)**2.2 for x in bytes.fromhex(color))+(1,)
 o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
navy='203449';skin='C88860';coat='168785';gold='ED973A';hair='40272A';white='F6E8D0'
r=joint('Paseante',(-8,11,.05))
piece(r,(0,0,1.15),(.237,.157,.355),coat)
piece(r,(0,0,.91),(.212,.15,.145),navy)
piece(r,(0,0,1.46),(.087,.087,.11),skin)
piece(r,(0,-.02,1.615),(.144,.146,.176),skin)
piece(r,(0,.032,1.686),(.156,.158,.15),hair)
piece(r,(0,0,1.748),(.164,.17,.1),gold)
piece(r,(0,-.139,1.74),(.164,.117,.021),gold)
piece(r,(0,-.165,1.59),(.024,.024,.03),skin)
piece(r,(0,.154,1.165),(.184,.102,.226),gold)
piece(r,(0,.222,1.107),(.147,.055,.092),'B6502D')
for i in [-1,1]:
 x=i*.108
 piece(r,(i*.057,-.154,1.629),(.013,.009,.019),hair)
 piece(r,(i*.14,0,1.61),(.024,.027,.039),skin)
 piece(r,(x,-.013,1.27),(.031,.153,.207),navy)
 a=joint('Brazo'+str(i),(i*.217,0,1.359),r)
 piece(a,(i*.03,0,-.16),(.079,.084,.215),coat)
 piece(a,(i*.04,-.026,-.422),(.057,.061,.159),skin)
 piece(a,(i*.04,-.06,-.57),(.057,.062,.083),skin)
 l=joint('Pierna'+str(i),(x,0,.9),r)
 piece(l,(0,0,-.195),(.105,.114,.252),navy)
 k=joint('Rodilla'+str(i),(0,0,-.406),l)
 piece(k,(0,0,-.178),(.081,.088,.236),'33516B')
 piece(k,(0,-.045,-.408),(.09,.151,.078),white)
 piece(k,(0,-.045,-.452),(.092,.154,.038),navy)
cam=bpy.data.objects.new('Paseo',bpy.data.cameras.new('Paseo'));c.objects.link(cam);s.camera=cam
cam.data.lens=25;cam.data.clip_start=.035;cam.data.clip_end=800
cam.location=(-8,14.4,1.98);cam.rotation_euler=(1.46,0,math.pi)
for name,file in [('Pasear.py','paseo.py'),('Mapa','walk.bin')]:
 t=bpy.data.texts.new(name);p=Path('trabajo')/file
 t.write(p.read_text(encoding='utf-8-sig') if file.endswith('py') else base64.b64encode(zlib.compress(p.read_bytes())).decode())
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  v=ar.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD';v.shading.background_type='VIEWPORT';v.shading.background_color=(.4,.69,.88)
exec(Path('trabajo/fachadas.py').read_text(encoding='utf-8-sig'))
B.object.select_all(action='DESELECT')
B.wm.save_as_mainfile(filepath=str(Path('Vilanova - Paseo.blend').resolve()))


