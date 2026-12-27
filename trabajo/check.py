import bpy,types,math
from mathutils import Vector
ns={'__name__':'check'}
exec(bpy.data.texts['Pasear.py'].as_string(),ns)
P=ns['Paseo']
t=types.SimpleNamespace(area=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D'),keys=set(),eye=False,phase=0,power=0)
# Test the actual screen axes, including oblique views and both camera modes.
count=0
for eye in (False,True):
 for yaw in (0, math.pi/2, math.pi, -math.pi/2, .73, -2.35):
  for key,sign in [('A',-1),('D',1)]:
   P.jump(t,0)
   t.eye=eye
   t.a=yaw
   t.pitch=.29
   t.power=0
   P.move(t,.05)
   start=Vector((t.x,t.y,0))
   right=t.area.spaces.active.region_3d.view_rotation @ Vector((1,0,0))
   t.keys.add(key)
   P.move(t,.05)
   delta=Vector((t.x,t.y,0))-start
   assert (delta-right*(sign*.09)).length < 1e-5, (key,eye,yaw,delta,right)
   count+=1
print('Controles laterales OK',count)
t.eye=False
t.power=0
for i in range(6):
 P.jump(t,i)
 assert ns['free'](t.x,t.y)
 P.move(t,.05)
 assert not t.power
 t.keys.add('W')
 for _ in range(120):
  P.move(t,.08)
  assert ns['free'](t.x,t.y)
 print(i,t.x,t.y)
 t.keys.clear()
 for _ in range(4):P.move(t,.08)
 assert not t.power
P.jump(t,0)
t.eye=True;P.move(t,.04)
assert all(o.hide_viewport for o in bpy.data.objects['Paseante'].children_recursive)
t.eye=False;P.move(t,.04)
assert not bpy.data.objects['Paseante'].hide_viewport
t.keys.add('W')
P.move(t,.05)
assert t.y<9 and t.power>0
print('OK')
