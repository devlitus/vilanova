import bpy,blf,gpu,base64,zlib,time,numpy as np
from math import sin,cos,pi,hypot
from mathutils import Vector,Euler
from gpu_extras.batch import batch_for_shader
from gpu_extras.presets import draw_texture_2d
O=bpy.data.objects
grid=zlib.decompress(base64.b64decode(bpy.data.texts['Mapa'].as_string()))
places=[
 (-3,9,.09,'Plaça de la Vila','El monumento central homenajea a Tomàs Ventosa.'),
 (12,71,1,'Plaça dels Cotxes','El colegio El Cim ocupa una antigua mansión de un indiano.'),
 (81,88,0,'Plaça de Miró de Montgròs','Al este de la Plaça dels Cotxes.'),
 (-192,211,pi,'Plaça de les Neus','Bajo esta plaza se conserva un refugio de la Guerra Civil.'),
 (-35,241,0,'Plaça de les Cols','En el extremo norte del modelo.'),
 (80,-130,pi,'Plaça de Soler i Gustems','Al sureste de la Plaça de la Vila.')]
def free(x,y):
 return abs(x)<248 and abs(y)<248 and grid[(1000+round(y*4))*2001+1000+round(x*4)]
def label(x,y,t,size=15,color=(1,1,1,1)):
 blf.size(0,size);blf.position(0,x,y,0);blf.color(0,*color);blf.draw(0,t)
def shape(points,color):
 sh=gpu.shader.from_builtin('UNIFORM_COLOR')
 b=batch_for_shader(sh,'TRIS',{'pos':points});sh.bind();sh.uniform_float('color',color);b.draw(sh)
def rect(x,y,w,h,col=(.03,.095,.13,.94)):
 shape([(x,y),(x+w,y),(x,y+h),(x,y+h),(x+w,y),(x+w,y+h)],col)
class Paseo(bpy.types.Operator):
 bl_idname='view3d.vilanova'
 bl_label='Vilanova | Pasear'
 def jump(self,i):
  self.x,self.y,self.a=places[i][:3];self.pitch=-.065;self.keys.clear()
 def hud(self):
  if bpy.context.area!=self.area:return
  W,H=bpy.context.region.width,bpy.context.region.height
  gpu.state.blend_set('ALPHA')
  try:
   if not hasattr(self,'texture'):
    a=np.frombuffer(grid,np.uint8).reshape(2001,2001)[::4,::4]
    pix=np.where(a[:,:,None]>0,[.84,.84,.74,1],[.08,.22,.26,1]).astype('f')
    self.texture=gpu.types.GPUTexture((501,501),format='RGBA32F',data=gpu.types.Buffer('FLOAT',pix.size,pix.ravel()))
   n=min(H-130,W-50,510) if self.big else 178
   x=W-n-24;y=H-n-30
   rect(x-5,y-5,n+10,n+10)
   draw_texture_2d(self.texture,(x,y),n,n)
   def point(u,v):return x+n*(.5+u/500),y+n*(.5+v/500)
   for i,(u,v,*_) in enumerate(places):
    X,Y=point(u,v);rect(X-7,Y-7,14,15,(.73,.27,.09,1));label(X-4,Y-5,str(i+1),12)
   X,Y=point(self.x,self.y);dx,dy=sin(self.a),-cos(self.a)
   shape([(X+dx*11,Y+dy*11),(X-dx*5+dy*6,Y-dy*5-dx*6),(X-dx*5-dy*6,Y-dy*5+dx*6)],(0,1,.85,1))
   d,j=min((hypot(self.x-p[0],self.y-p[1]),i) for i,p in enumerate(places))
   rect(22,H-118,440,88)
   label(38,H-54,'VILANOVA I LA GELTRÚ     /     CENTRE',13,(.49,.91,.81,1))
   label(38,H-82,places[j][3] if d<25 else 'Cerca de '+places[j][3],21)
   label(38,H-104,places[j][4] if d<25 else f'{round(d)} m en línea recta',14)
   if self.big:
    rect(22,H-299,287,171)
    for i,p in enumerate(places):label(39,H-155-25*i,str(i+1)+'    '+p[3])
   rect(22,18,735,52)
   label(38,48,'WASD  Caminar     ← →  Girar     ↑ ↓  Mirar     Shift  Correr     V  Vista     M  Mapa     1–6  Viajar     Esc  Salir',14)
   label(38,28,'© OpenStreetMap contributors   ·   ODbL   /   500 × 500 m   /   Norte arriba   /   Reconstrucción interpretativa',12,(.66,.82,.83,1))
  finally:gpu.state.blend_set('NONE')
 def move(self,dt):
  K=self.keys
  self.a+=dt*1.85*(('LEFT_ARROW'in K)-('RIGHT_ARROW'in K))
  self.pitch=max(-1,min(.8,self.pitch+dt*(('UP_ARROW'in K)-('DOWN_ARROW'in K))))
  f=('W'in K)-('S'in K);r=('D'in K)-('A'in K)
  forward_x,forward_y=sin(self.a),-cos(self.a)
  # En el plano XY, la derecha de la cámara es el avance girado -90°.
  right_x,right_y=forward_y,-forward_x
  length=dt*(5 if K.intersection({'LEFT_SHIFT','RIGHT_SHIFT'}) else 1.8)/max(1,hypot(f,r))
  step_x=(forward_x*f+right_x*r)*length/4
  step_y=(forward_y*f+right_y*r)*length/4
  x,y=self.x,self.y
  for _ in range(4):
   X=self.x+step_x;Y=self.y+step_y
   if free(X,self.y):self.x=X
   if free(self.x,Y):self.y=Y
  dist=hypot(self.x-x,self.y-y);self.phase+=dist*4.2
  self.power=max(0,min(1,self.power+dt*(8 if dist else -8)))
  t=self.power*sin(self.phase)
  root=O['Paseante'];root.location=(self.x,self.y,.05+.034*abs(t));root.rotation_euler.z=self.a
  for i in [-1,1]:
   O['Pierna'+str(i)].rotation_euler.x=.49*i*t
   O['Rodilla'+str(i)].rotation_euler.x=-.59*max(0,i*cos(self.phase))*self.power
   O['Brazo'+str(i)].rotation_euler.x=-.46*i*t
  q=Euler((pi/2+self.pitch,0,self.a+pi)).to_quaternion()
  pos=Vector((self.x,self.y,1.63 if self.eye else 1.44))
  back=q@Vector((0,0,1))
  if self.eye:pos-=back*.34
  else:
   for i in range(1,36):
    test=pos+back*.1
    if not free(test.x,test.y) or test.z<.3:break
    pos=test
  hidden=self.eye or i<7
  if root.hide_viewport!=hidden:
   for ob in root.children_recursive+[root]:ob.hide_viewport=hidden
  cam=O['Paseo'];cam.location=pos;cam.rotation_euler=q.to_euler()
  rv=self.area.spaces.active.region_3d
  rv.view_rotation=q;rv.view_distance=2;rv.view_location=pos-back*2
  self.area.tag_redraw()
 def modal(self,c,e):
  if e.type=='ESC':
   c.window_manager.event_timer_remove(self.timer)
   bpy.types.SpaceView3D.draw_handler_remove(self.handle,'WINDOW')
   for ob in O['Paseante'].children_recursive+[O['Paseante']]:ob.hide_viewport=False
   self.area.spaces.active.region_3d.view_perspective='CAMERA'
   self.area.tag_redraw();return {'FINISHED'}
  if e.type=='WINDOW_DEACTIVATE':self.keys.clear();self.drag=False
  if e.type=='RIGHTMOUSE':self.drag=e.value=='PRESS'
  if e.type=='MOUSEMOVE' and self.drag:
   self.a-=(e.mouse_x-e.mouse_prev_x)*.005;self.pitch+=(e.mouse_y-e.mouse_prev_y)*.005
  nums=['ONE','TWO','THREE','FOUR','FIVE','SIX']
  if e.value=='PRESS' and not e.is_repeat:
   self.keys.add(e.type)
   if e.type in nums:self.jump(nums.index(e.type))
   if e.type=='V':self.eye=not self.eye
   if e.type=='M':self.big=not self.big
  if e.value=='RELEASE':self.keys.discard(e.type)
  if e.type=='TIMER':
   now=time.monotonic();self.move(min(.09,now-self.last));self.last=now
  return {'RUNNING_MODAL'}
 def invoke(self,c,e):
  self.area=c.area;self.keys=set();self.phase=self.power=0;self.big=self.eye=self.drag=False
  self.jump(0);v=c.space_data;v.region_3d.view_perspective='PERSP';v.lens=27;v.clip_start=.035;v.clip_end=800
  v.show_region_toolbar=False;v.show_region_ui=False;v.show_gizmo=False
  self.move(0);self.last=time.monotonic()
  self.handle=bpy.types.SpaceView3D.draw_handler_add(self.hud,(),'WINDOW','POST_PIXEL')
  self.timer=c.window_manager.event_timer_add(.025,window=c.window);c.window_manager.modal_handler_add(self)
  return {'RUNNING_MODAL'}
def start():
 w=bpy.context.window_manager.windows[0]
 a=max((a for a in w.screen.areas if a.type=='VIEW_3D'),key=lambda a:a.width*a.height)
 with bpy.context.temp_override(window=w,area=a,region=next(r for r in a.regions if r.type=='WINDOW')):
  bpy.ops.view3d.vilanova('INVOKE_DEFAULT')
if __name__=='__main__':
 bpy.utils.register_class(Paseo)
 bpy.app.timers.register(start,first_interval=.6)




