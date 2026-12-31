"""Prueba continua de las aproximaciones exteriores de B01 desde Pasear.cmd."""
import hashlib
import json
import os
import shutil
import sys
import time
import traceback
import uuid
from datetime import datetime
from math import atan2, dist, remainder, tau
from pathlib import Path
from types import SimpleNamespace


def comprobar(ok, mensaje):
    if not ok:
        raise RuntimeError(mensaje)


def leer(ruta):
    return json.loads(ruta.read_bytes())


def guardar(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def preparar(root):
    sys.path.insert(0, str(root / "app/proyecto/geodatos/lib"))
    import shapely as sh
    from marcha_escritorio_b01 import PRUEBAS, anillo_b01

    # Enlaces de ensayo sobre walk.bin. No forman parte del juego.
    vila = [-3, 9]
    diana = leer(PRUEBAS / "diana-b01.json")["rodeo"]["xy"]
    neus = leer(PRUEBAS / "neus-b01.json")["ruta"][:3]
    sur = [vila, [-5.25, -.5], [-5.5, -.75], [-21.5, -19.5], [-27.75, -25.75],
           [-26.5, -40], *diana[2::-1]]
    norte = [vila, [-18, 7.75], [-29.25, 6.5], [-37.75, 2.75], [-39.25, 3], [-47.25, 12],
             [-62, 48.75], [-62.25, 53.25], [-64.25, 56], [-78, 89.75], [-80.5, 94.75],
             [-93, 126.75], [-93.25, 132.25], [-97.5, 137], [-111.5, 169.25], [-113, 174.5],
             [-127.75, 209.25], [-140.25, 208], [-150.5, 204], [-156.75, 198.25],
             [-168, 198.75], neus[0]]
    tramos = leer(PRUEBAS / "tramos-b01.json")
    zona = sh.Polygon(anillo_b01())
    restringidos = sh.union_all([sh.LineString(t["xy"]) for t in tramos if t["acceso"] == "restringido"])
    cruces = sh.MultiPoint([diana[1], diana[10]])
    for xy in (sur, diana, norte, neus):
        eje = sh.LineString(xy)
        comprobar(zona.covers(eje), "Ruta fuera de B01")
        cortes = eje.intersection(restringidos)
        comprobar(cortes.is_empty or cruces.covers(cortes), f"Corte inesperado {cortes}")
    return dict(escolapis=sur, rambla=diana, escolapis_vuelta=diana[::-1], vila_sur=sur[::-1],
                neus=norte, iglesia=neus, neus_vuelta=neus[::-1], vila_norte=norte[::-1])


def ejecutar():
    import win32con
    import win32process
    import win32service
    import psutil

    root = Path(__file__).resolve().parents[1]
    rutas = preparar(root)
    base = root / "explora/pruebas/lanzadores/revision-cmd-b01"
    run = base / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    (run / "startup").mkdir(parents=True)
    shutil.copyfile(__file__, run / "startup/revision_cmd_b01.py")
    guardar(run / "rutas.json", rutas)
    print(run, flush=True)

    def huellas():
        return {f: [p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()]
                for f in ("Pasear.cmd", "Vilanova - Paseo.blend", "trabajo/iniciar.py",
                          "trabajo/paseo.py", "trabajo/walk.bin") if (p := root / f)}

    antes = huellas()
    exe = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
    nombre = "B01_" + uuid.uuid4().hex
    escritorio = win32service.CreateDesktop(nombre, 0, 0xC7, None)
    si = win32process.STARTUPINFO()
    si.lpDesktop = nombre
    si.dwFlags = win32con.STARTF_USESHOWWINDOW
    si.wShowWindow = win32con.SW_HIDE
    env = dict(os.environ, B01_REVISION=str(run), BLENDER_SYSTEM_SCRIPTS=str(run),
               BLENDER_USER_CONFIG=str(run), TEMP=str(run), TMP=str(run))
    ph, th, pid, _ = win32process.CreateProcess(os.environ["ComSpec"], "cmd.exe /d /c Pasear.cmd",
                                              None, None, False, 0, env, str(root), si)
    inicio = time.monotonic()
    proc = None
    while time.monotonic() - inicio < 30 and proc is None:
        for p in psutil.process_iter(["name", "ppid"]):
            if p.info["name"] == "blender.exe" and p.info["ppid"] == pid:
                if Path(p.exe()) == exe and "Vilanova - Paseo.blend" in p.cmdline():
                    proc = p
                    break
        time.sleep(.1)
    comprobar(proc is not None, "No se encontró la instancia hija del lanzador")
    try:
        codigo = proc.wait(180)
    except psutil.TimeoutExpired:
        # Solo puede cerrarse la instancia de prueba creada en este escritorio.
        if proc.is_running() and proc.ppid() == pid and Path(proc.exe()) == exe:
            proc.terminate()
            proc.wait(15)
        raise
    finally:
        escritorio.CloseDesktop()
    guardar(run / "control.json", dict(archivos=antes, iguales=huellas() == antes, codigo=codigo))
    comprobar(codigo == 0 and leer(run / "control.json")["iguales"], "Revisar cierre y huellas")
    if (run / "error.txt").exists():
        raise RuntimeError((run / "error.txt").read_text("utf-8"))
    resultado = leer(run / "resultado.json")
    comprobar(resultado["pid"] == proc.pid and len(resultado["etapas"]) == len(rutas), "Falta evidencia")
    for nombre in ["inicio", *rutas]:
        comprobar((run / (nombre + ".png")).stat().st_size > 10000, nombre)
    print(json.dumps(resultado, indent=2))


def probar(run):
    import bpy
    import gc
    import gpu

    root = run.parents[4]
    for _ in range(120):
        ventana = bpy.context.window_manager.windows[0]
        if (Path(bpy.data.filepath) == root / "Vilanova - Paseo.blend"
                and any(o.bl_idname == "VIEW3D_OT_vilanova" for o in ventana.modal_operators)):
            break
        yield .2
    else:
        raise RuntimeError("Operador de paseo ausente")
    op = next(o for o in gc.get_objects() if type(o).__name__ == "Paseo" and hasattr(o, "keys"))
    espacio = op.move.__globals__
    comprobar(espacio["grid"] == (root / "trabajo/walk.bin").read_bytes(), "Rejilla distinta")
    comprobar(bpy.data.texts["Pasear.py"].as_string() == (root / "trabajo/paseo.py").read_text("utf-8"),
              "Controlador distinto")
    libre = espacio["free"]
    rutas = leer(run / "rutas.json")
    informe = dict(pid=os.getpid(), version=bpy.app.version_string, gpu=gpu.platform.renderer_get(),
                   ventana=[ventana.width, ventana.height], etapas={})

    def posicion():
        return op.x, op.y

    def tecla(tipo, valor):
        evento = SimpleNamespace(type=tipo, value=valor, is_repeat=False)
        comprobar(op.modal(bpy.context, evento) == {"RUNNING_MODAL"}, tipo)

    def foto(nombre):
        with bpy.context.temp_override(window=ventana, area=op.area):
            res = bpy.ops.screen.screenshot(filepath=str(run / (nombre + ".png")))
        comprobar(res == {"FINISHED"}, nombre)

    yield 1.
    comprobar(posicion() == (-3, 9) and not op.keys, "Inicio inesperado")
    foto("inicio")
    for nombre, ruta in rutas.items():
        comprobar(dist(posicion(), ruta[0]) < 1e-8, f"Discontinuidad en {nombre}")
        pasos = 0
        metros = 0.
        for x, y in ruta[1:]:
            angulo = remainder(atan2(x - op.x, op.y - y) - op.a, tau)
            giro = "LEFT_ARROW" if angulo > 0 else "RIGHT_ARROW"
            tecla(giro, "PRESS")
            restante = abs(angulo) / 1.85
            while restante > 1e-12:
                dt = min(restante, .025)
                op.move(dt)
                restante -= dt
            tecla(giro, "RELEASE")
            while (resto := dist(posicion(), (x, y))) > 1e-8:
                tecla("W", "PRESS")
                for _ in range(48):
                    antes = posicion()
                    paso = min(.045, dist(antes, (x, y)))
                    if paso <= 1e-8:
                        break
                    op.move(paso / 1.8)
                    avance = dist(antes, posicion())
                    comprobar(libre(*posicion()) and abs(avance - paso) < 1e-10,
                              f"Colisión en {nombre} desde {antes} hacia {(x,y)}")
                    metros += avance
                    pasos += 1
                tecla("W", "RELEASE")
                comprobar(dist(posicion(), (x, y)) < resto, "Sin avance")
                yield .01
        yield .3
        avatar = list(bpy.data.objects["Paseante"].location[:2])
        comprobar(dist(avatar, posicion()) < .00002 and not op.keys, "Avatar o teclas")
        foto(nombre)
        informe["etapas"][nombre] = dict(pasos=pasos, metros=metros, avatar=avatar,
                                         error_m=dist(posicion(), ruta[-1]))
        guardar(run / "avance.json", informe)
    comprobar(not bpy.data.is_dirty, "Cambios en la instancia")
    guardar(run / "resultado.json", informe)


def register():
    import bpy
    run = Path(os.environ["B01_REVISION"])
    prueba = probar(run)

    def tick():
        try:
            return next(prueba)
        except StopIteration:
            pass
        except Exception:
            (run / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        bpy.ops.wm.quit_blender()
        return None

    bpy.app.timers.register(tick, first_interval=2.5, persistent=True)


def unregister():
    pass


if __name__ == "__main__":
    ejecutar()
