"""Paseo de prueba en primera persona por Centrevila, exclusivamente en memoria."""
import json
import os
import sys
import time
import traceback
from math import cos, dist, pi, sin
from pathlib import Path
from types import SimpleNamespace
import bpy
import blf
import gpu
import numpy as np
from gpu_extras.batch import batch_for_shader
from gpu_extras.presets import draw_texture_2d
from mathutils import Euler, Vector, Matrix

sys.path.insert(0, str(Path(__file__).parent))
from paso_b01 import Calles, verificar

base = Path(sys.argv[sys.argv.index("--")+1])
ensayo = Path(os.environ["B01_ENSAYO"]) if os.getenv("B01_ENSAYO") else None
calles = Calles(base)
datos = json.loads((base / "objetos.json").read_bytes())
lugares = [dict(lot="B01", name="Plaça de la Vila", walk=[-3, 9, .09])] + datos["lotes"]
# Orientar las salidas periféricas hacia calles y fachadas interiores sin moverlas.
orientacion = {"B01-T1909": 2.44, "B01-T1911": 2.478, "B01-T1912": 1.36,
               "B01-T2008": 2.45, "B01-T2111": -1.187}
if len(lugares) != 14 or not all(calles.libre(*p["walk"][:2]) for p in lugares):
    raise ValueError("Revisar destinos de Centrevila")


def malla(nombre, v, f, c):
    m = bpy.data.meshes.new(nombre)
    m.vertices.add(len(v))
    m.vertices.foreach_set("co", np.ascontiguousarray(v, "f").ravel())
    m.loops.add(f.size)
    m.loops.foreach_set("vertex_index", np.ascontiguousarray(f, "i").ravel())
    m.polygons.add(len(f))
    m.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype="i"))
    m.update(calc_edges=True)
    por_vertice = nombre == "Suelo"
    color = m.color_attributes.new(name="Color", type="BYTE_COLOR", domain="POINT" if por_vertice else "CORNER")
    rgba = np.ones((len(c), 4), dtype="f")
    rgba[:, :3] = c/255
    color.data.foreach_set("color_srgb", (rgba if por_vertice else np.repeat(rgba,3,axis=0)).ravel())
    return m


def construir():
    # Escena nueva en la instancia de fábrica. No se abre ninguna escena del usuario.
    mundo = bpy.data.scenes.new("Centrevila · B01")
    bpy.context.window.scene = mundo
    piezas = {}
    with np.load(base / "mallas.npz") as archivo:
        for nombre in (k[:-2] for k in archivo if k.endswith("/v")):
            piezas[nombre] = malla(nombre, *(archivo[nombre+"/"+s] for s in "vfc"))
    for nombre in ("Suelo", "Casas", "Centro", "Perímetro"):
        mundo.collection.objects.link(bpy.data.objects.new(nombre, piezas[nombre]))
    return piezas, mundo.collection


piezas, coleccion = construir()


def instancias():
    # Convención de los módulos originales de Explora, con Z vertical en Blender.
    for f in datos["fachadas"]:
        x,y,z,dx,dy,w,h,tipo = (f[k] for k in ("x","y","z","dx","dy","w","h","kind"))
        pisos = max(1,min(9, f["n"] or int(h/3.3+.5), int(h/2.5)))
        alto = h/(4+3.25*(pisos-1)+.42)
        pendiente = min(.055, max(-.055, f["slope"]/w))
        def planta(pieza, dz, ancho=w-.006, off=0, modelo=tipo):
            escala = ancho/[15,10.8,8.7,6.1,4.4][modelo-1]
            return (f"F0{modelo}-{pieza}", x+dx*.077-dy*off,y+dy*.077+dx*off,
                    z+dz*alto+pendiente*off, dx, dy, escala, .83, alto)
        if not f["comercio"]:
            yield planta(0 if f["local"] else 4, 0)
        elif f.get("portal"):
            p = f["portal"]
            yield planta(4, 0, p["w"]-.025, p["off"], 5 if p["estrecho"] else tipo)
        for i in range(1, pisos):
            yield planta(1 if i==1 else 2, 4+3.25*(i-1))
        yield planta(3, 4+3.25*(pisos-1))
    for o in datos["locales"]:
        tipo,x,y,z,dx,dy = (o[k] for k in ("tipo","x","y","z","dx","dy"))
        if tipo == "cinema":
            for k in ("cinema","cinema-llum"):
                yield (k,x+dx*.059,y+dy*.059,z,dx,dy,1,1,1)
        elif tipo == "terrassa":
            yield (tipo,x,y,z,dx,dy,1,1,1)
        else:
            d = .48 if o.get("porxo") else .092
            yield (tipo,x+dx*d,y+dy*d,z,dx,dy,(o["width"]-.022)/5,.79,o["sy"])
    for o in datos["muebles"]:
        x,y,a = o["x"],o["y"],o["a"]
        for tipo in (["fanals","vidre"] if o["tipo"]=="fanals" else ["bici"]):
            yield (tipo,x,y,calles.altura(x,y)+.024,sin(a),-cos(a),1,1,1)


modulos = list(instancias())
centros = np.array([m[1:3] for m in modulos])
visibles = {}
reserva = []


def actualizar(x, y):
    activos = set(np.flatnonzero(np.sum((centros-[x,y])**2, axis=1) < 82**2))
    for idx in visibles.keys()-activos:
        reserva.append(visibles.pop(idx))
    for idx in activos-visibles.keys():
        nombre,u,v,z,dx,dy,sx,sy,sz = modulos[idx]
        if reserva:
            ob = reserva.pop()
            ob.data = piezas[nombre]
            ob.hide_viewport = False
        else:
            ob = bpy.data.objects.new("Detalle", piezas[nombre])
            coleccion.objects.link(ob)
        ob.matrix_world = Matrix(((-dy*sx,-dx*sy,0,u),(dx*sx,-dy*sy,0,v),
                                  (0,0,sz,z),(0,0,0,1)))
        visibles[idx] = ob
    for ob in reserva:
        ob.hide_viewport = True


def rotulo(x,y,texto,tam=14,color=(1,1,1,1)):
    blf.position(0,x,y,0)
    blf.size(0,tam)
    blf.color(0,*color)
    blf.draw(0,texto)


def fondo(x,y,w,h):
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    b = batch_for_shader(shader, "TRI_FAN", {"pos":[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]})
    shader.bind()
    shader.uniform_float("color",(.019,.059,.074,.94))
    b.draw(shader)


class PaseoB01(bpy.types.Operator):
    bl_idname = "view3d.centrevila_b01"
    bl_label = "Centrevila B01"
    def destino(self, i):
        self.indice = i % len(lugares)
        self.x, self.y, self.angulo = lugares[self.indice]["walk"]
        self.angulo = orientacion.get(lugares[self.indice]["lot"], self.angulo)
        self.pitch = -.08
        self.teclas.clear()

    def dibujar(self):
        if bpy.context.area != self.area:
            return
        if ensayo and self.midiendo:
            self.redibujos.append(time.perf_counter_ns())
        w,h = bpy.context.region.width, bpy.context.region.height
        gpu.state.blend_set("ALPHA")
        try:
            fondo(22,h-120,385,75)
            rotulo(38,h-72,"CENTREVILA     /     B01     ·     PRUEBA DE ESCRITORIO",13,(.47,.89,.76,1))
            cerca = min(lugares, key=lambda p: dist(p["walk"][:2],(self.x,self.y)))
            rotulo(38,h-101,cerca["lot"]+"   "+cerca["name"],18)
            fondo(22,18,min(875,w-44),55)
            rotulo(38,51,"WASD  Caminar     Flechas  Girar y mirar     Shift  Correr     M  Mapa     RePág / AvPág  Lotes     Inicio  Vila     Esc  Salir")
            rotulo(38,30,"ICGC · Catastro · © OpenStreetMap contributors (ODbL)     /     Reconstrucción estimada     /     Solo B01",12,(.63,.8,.82,1))
            if self.mapa:
                if not hasattr(self,"textura"):
                    a = np.zeros((847,680),bool)
                    a[44:,:] = calles.paso[::4,::4][:803,:680]
                    a[0:44,401:596] = calles.sur[2:90:2,::2]
                    pix = np.where(a[:,:,None],[.80,.75,.66,1],[.05,.14,.17,1]).astype("f")
                    self.textura = gpu.types.GPUTexture((680,847),format="RGBA32F",
                                       data=gpu.types.Buffer("FLOAT",pix.size,pix.ravel()))
                escala = min((h-144)/847,(w-90)/680,.8)
                izq, abajo = w-45-680*escala, 90
                fondo(izq-5,abajo-5,680*escala+10,847*escala+10)
                draw_texture_2d(self.textura,(izq,abajo),680*escala,847*escala)
                for sitio in lugares:
                    x,y,_ = sitio["walk"]
                    rotulo(izq+(516+x)*escala,abajo+(294+y)*escala,sitio["lot"][-5:],13,(1,.46,.15,1))
                u,v = izq+(516+self.x)*escala, abajo+(294+self.y)*escala
                fondo(u-7,v-7,14,14)
                rotulo(u-4,v-5,"●",14,(0,1,.75,1))
        finally:
            gpu.state.blend_set("NONE")

    def mover(self, dt):
        k = self.teclas
        self.angulo += dt*1.85*(("LEFT_ARROW" in k)-("RIGHT_ARROW" in k))
        self.pitch = max(-1, min(.8,self.pitch+dt*(("UP_ARROW" in k)-("DOWN_ARROW" in k))))
        frente,lado = ("W" in k)-("S" in k), ("D" in k)-("A" in k)
        resto = dt*(5 if k & {"LEFT_SHIFT","RIGHT_SHIFT"} else 1.8)
        while (frente or lado) and resto > 1e-10:
            paso = min(.05, resto)
            self.x,self.y = calles.avanzar(self.x,self.y,self.angulo,frente,lado,paso)
            resto -= paso
        if dist(self.ultimo, (self.x,self.y)) > 8:
            actualizar(self.x,self.y)
            self.ultimo = self.x,self.y
        q = Euler((pi/2+self.pitch,0,self.angulo+pi)).to_quaternion()
        pos = Vector((self.x,self.y,calles.altura(self.x,self.y)+1.63))
        rv = self.area.spaces.active.region_3d
        rv.view_rotation = q
        rv.view_distance = 2
        rv.view_location = pos-q@Vector((0,0,2))
        self.area.tag_redraw()

    def modal(self,c,e):
        if e.type=="ESC" and e.value=="PRESS":
            c.window_manager.event_timer_remove(self.timer)
            bpy.types.SpaceView3D.draw_handler_remove(self.hud,"WINDOW")
            self.area.tag_redraw()
            return {"FINISHED"}
        if e.type=="WINDOW_DEACTIVATE":
            self.teclas.clear()
            self.arrastre = False
        if e.type=="RIGHTMOUSE":
            self.arrastre = e.value=="PRESS"
        if self.arrastre and e.type=="MOUSEMOVE":
            self.angulo -= (e.mouse_x-e.mouse_prev_x)*.005
            self.pitch = min(.8,max(-1,self.pitch+(e.mouse_y-e.mouse_prev_y)*.005))
        if e.value=="PRESS" and not e.is_repeat:
            self.teclas.add(e.type)
            if e.type=="HOME":
                self.destino(0)
            elif e.type in ("PAGE_UP","PAGE_DOWN"):
                self.destino(self.indice+(1 if e.type=="PAGE_DOWN" else -1))
            elif e.type=="M":
                self.mapa = not self.mapa
        if e.value=="RELEASE":
            self.teclas.discard(e.type)
        if e.type=="TIMER":
            ahora = time.monotonic()
            self.mover(min(.09,ahora-self.antes))
            self.antes = ahora
        return {"RUNNING_MODAL"}

    def invoke(self,c,e):
        self.area = c.area
        self.teclas = set()
        self.mapa = self.arrastre = False
        if ensayo:
            self.midiendo = False
            self.redibujos = []
        self.ultimo = (1e6,1e6)
        self.destino(0)
        v = c.space_data
        v.overlay.show_overlays = v.show_region_toolbar = v.show_region_ui = v.show_gizmo = False
        v.region_3d.view_perspective = "PERSP"
        v.lens, v.clip_start, v.clip_end = 26, .035, 850
        v.shading.type = "SOLID"
        v.shading.color_type = "VERTEX"
        v.shading.light = "STUDIO"
        v.shading.background_type = "VIEWPORT"
        v.shading.background_color = (.37,.64,.87)
        v.shading.show_cavity = True
        v.shading.cavity_type = "WORLD"
        v.shading.curvature_ridge_factor = .65
        self.mover(0)
        self.antes = time.monotonic()
        self.hud = bpy.types.SpaceView3D.draw_handler_add(self.dibujar,(),"WINDOW","POST_PIXEL")
        self.timer = c.window_manager.event_timer_add(.025,window=c.window)
        c.window_manager.modal_handler_add(self)
        if ensayo:
            pruebas(self)
        return {"RUNNING_MODAL"}


def pruebas(op):
    ventana = bpy.context.window
    def tecla(tipo, valor="PRESS"):
        return op.modal(bpy.context, SimpleNamespace(type=tipo,value=valor,is_repeat=False))

    def foto(nombre):
        with bpy.context.temp_override(window=ventana,area=op.area):
            if bpy.ops.screen.screenshot_area(filepath=str(ensayo / (nombre+".png"))) != {"FINISHED"}:
                raise RuntimeError(nombre)

    def pasos():
        yield 1.
        informe = dict(version=bpy.app.version_string,gpu=gpu.platform.renderer_get(),puntos=[],
                       triangulos={k:len(piezas[k].polygons) for k in ("Suelo","Casas","Centro","Perímetro")})
        if os.getenv("B01_CATALOGO") == "1":
            from vistas_catalogo_b01 import revisar
            yield from revisar(op, calles, informe, foto)
            if tecla("ESC") != {"FINISHED"}:
                raise RuntimeError("Sin salida")
            informe["salida"] = "FINISHED"
            (ensayo/"control.json").write_text(json.dumps(informe,indent=2),"utf8")
            yield .3
            return
        foto("inicio")
        tecla("M")
        yield .35
        foto("mapa")
        if not op.mapa or not hasattr(op,"textura"):
            raise RuntimeError("Mapa no dibujado")
        tecla("M")
        yield .35
        inicio = op.x,op.y
        tecla("W")
        op.midiendo = True
        yield 3.
        op.midiendo = False
        tecla("W","RELEASE")
        if len(op.redibujos)<3:
            raise RuntimeError("Sin redibujados suficientes para medir el paseo")
        ms = np.diff(np.asarray(op.redibujos,dtype=np.int64))/1e6
        informe["redibujado_vila"] = dict(
            fuente="SpaceView3D.POST_PIXEL", resolucion=[op.area.width,op.area.height],
            muestras=len(ms), mediana_ms=float(np.median(ms)), p95_ms=float(np.percentile(ms,95)),
            maximo_ms=float(np.max(ms)), intervalo_total_ms=float(ms.sum()), intervalos_ms=ms.tolist())
        informe["avance"] = dist(inicio,(op.x,op.y))
        if informe["avance"] < .5:
            raise RuntimeError("Sin avance desde la Vila")
        foto("marcha")
        antes = op.x,op.y,op.angulo,op.pitch
        tecla("W")
        tecla("LEFT_ARROW")
        tecla("RIGHTMOUSE")
        tecla("WINDOW_DEACTIVATE","NOTHING")
        yield .3
        if op.teclas or op.arrastre or antes != (op.x,op.y,op.angulo,op.pitch):
            raise RuntimeError("Movimiento al desactivar la ventana")
        informe["pausa_ventana"] = True
        for movimiento in ("S","A","D","W"):
            previo = op.x,op.y
            tecla(movimiento)
            op.mover(.05)
            tecla(movimiento,"RELEASE")
            if abs(dist(previo,(op.x,op.y))-.09)>1e-8:
                raise RuntimeError("Sin movimiento con " + movimiento)
        if dist(antes[:2],(op.x,op.y)) > 1e-8:
            raise RuntimeError("Movimiento lateral o marcha atrás")
        tecla("LEFT_SHIFT")
        tecla("W")
        op.mover(.05)
        if abs(dist(antes[:2],(op.x,op.y))-.25)>1e-8:
            raise RuntimeError("No corre")
        tecla("HOME")
        for giro in ("LEFT_ARROW","UP_ARROW","RIGHT_ARROW","DOWN_ARROW"):
            tecla(giro)
            op.mover(.05)
            tecla(giro,"RELEASE")
        if dist((op.angulo,op.pitch),(.09,-.08)) > 1e-8:
            raise RuntimeError("Giro o inclinación")
        for i in range(1,14):
            tecla("PAGE_DOWN")
            yield .3
            p = lugares[i]
            if op.indice!=i or dist((op.x,op.y),p["walk"][:2])>1e-8:
                raise RuntimeError(p["lot"])
            foto(p["lot"])
            informe["puntos"].append([p["lot"],op.x,op.y,calles.altura(op.x,op.y),len(visibles)])
            tecla("W")
            for _ in range(10):
                op.mover(.05)
            tecla("W","RELEASE")
            avance = dist((op.x,op.y),p["walk"][:2])
            if avance < .89:
                raise RuntimeError("Arranque bloqueado en " + p["lot"])
            informe["puntos"][-1].append(avance)
        tecla("PAGE_UP")
        if op.indice != 12:
            raise RuntimeError("No retrocede")
        tecla("HOME")
        yield .3
        if (op.x,op.y) != inicio:
            raise RuntimeError("Sin retorno a la Vila")
        d = verificar(calles)
        informe["resumen"] = d["resumen"]
        (ensayo/"tramos.json").write_text(json.dumps(d,indent=2),"utf8")
        margen = verificar(Calles(base, diagnostico=True))
        informe["diagnostico_1mm"] = margen["resumen"]
        (ensayo/"diagnostico-1mm.json").write_text(json.dumps(margen,indent=2),"utf8")
        recortes = json.loads((base/"recortes.json").read_bytes())
        if set(recortes) != {k for k,r in d["tramos"].items() if r["resultado"]=="Perímetro"}:
            raise RuntimeError("Revisar cortes de perímetro")
        interior = verificar(calles,recortes)
        informe["recortes_1mm"] = interior["resumen"]
        (ensayo/"recortes-1mm.json").write_text(json.dumps(interior,indent=2),"utf8")
        if tecla("ESC") != {"FINISHED"}:
            raise RuntimeError("Sin salida")
        informe["salida"] = "FINISHED"
        (ensayo/"control.json").write_text(json.dumps(informe,indent=2),"utf8")
        yield .3

    it = pasos()
    def tick():
        try:
            return next(it)
        except StopIteration:
            pass
        except Exception:
            (ensayo / "error.txt").write_text(traceback.format_exc(), "utf8")
        bpy.ops.wm.quit_blender()
        return None
    bpy.app.timers.register(tick,first_interval=.5)


def iniciar():
    w = bpy.context.window_manager.windows[0]
    a = max((a for a in w.screen.areas if a.type=="VIEW_3D"),key=lambda a:a.width*a.height)
    with bpy.context.temp_override(window=w,area=a,region=next(r for r in a.regions if r.type=="WINDOW")):
        bpy.ops.view3d.centrevila_b01("INVOKE_DEFAULT")


bpy.context.preferences.view.show_splash = False
bpy.utils.register_class(PaseoB01)
bpy.app.timers.register(iniciar,first_interval=.25)
