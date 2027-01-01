"""Variante independiente de Pasear B01. No escribe en los paquetes de Explora."""
import json
import os
import subprocess
import sys
import tempfile
import traceback
from datetime import datetime
from math import atan2, dist, pi
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"trabajo"))
DESTINO = ROOT/"explora/pruebas/lanzadores"
PRUEBA = os.getenv("PONT_PRUEBAS")
SALIDA = (16.5,320.25,pi/2)
TRAMOS = ["B01-T2011-"+k for k in ("151043682-02","802728494-01","802728495-01")]


def exigir(ok,msg):
    if not ok:
        raise RuntimeError(msg)


def modificar(carpeta):
    import numpy as np
    from modelo_pont_b01 import BASE,portal
    from paso_b01 import Calles,caminar,verificar

    with np.load(carpeta/"mallas.npz") as archivo:
        datos = dict(archivo)
    v,f,c = (datos["Casas/"+s] for s in "vfc")
    # Las fincas contiguas comparten XY, pero tienen índices independientes.
    proximos = np.flatnonzero((v[:,0]>23)&(v[:,0]<28)&(v[:,1]>318)&(v[:,1]<323))
    indices = [i for i in proximos if i+8<=len(v)
               and np.allclose(v[i:i+8,:2],np.tile(np.roll(BASE,1,axis=0),(2,1)),rtol=0,atol=.001)]
    exigir(len(indices)==1,"Cambió la huella de la parte 3")
    i = indices[0]
    caras = ((f>=i)&(f<i+8))
    exigir(caras.all(axis=1).sum()==caras.any(axis=1).sum()==10,"Revisar el cuerpo catastral")
    otras = ~caras.any(axis=1)
    a,b,d = portal()
    datos["Casas/v"] = np.concatenate((v,a))
    datos["Casas/f"] = np.concatenate((f[otras],b+len(v)))
    datos["Casas/c"] = np.concatenate((c[otras],d))
    np.savez(carpeta/"mallas.npz",**datos)
    del datos
    ruta = carpeta/"objetos.json"
    objetos = json.loads(ruta.read_bytes())
    bocas = [r for r in objetos["fachadas"] if r["ref"]=="3349309CF9634N" and r["kind"]==5
             and r["lot"]=="B01-T2011" and 320.4<r["y"]<320.6 and 23<r["x"]<28]
    exigir(len(bocas)==2 and not any(r["comercio"] for r in bocas),"Revisar frentes")
    objetos["fachadas"] = [r for r in objetos["fachadas"] if r not in bocas]
    ruta.write_text(json.dumps(objetos),"utf8")
    original = Calles(carpeta)
    with np.load(carpeta/"paso.npz") as archivo:
        nav = dict(archivo)
    # Rectángulo inscrito en el vano menor, con margen para el redondeo de 12,5 cm.
    nav["paso"][1000+1278:1000+1286,2064+93:2064+112] = 1
    y,x = np.where(nav["paso"]!=original.paso)
    exigir(len(x)>0 and all(original.dentro((i-2064)/4,(j-1000)/4)
                            for i,j in zip(x,y)),"Revisar las celdas del paso")
    np.savez(carpeta/"paso.npz",**nav)
    nuevo = Calles(carpeta)
    exigir(nuevo.libre(*SALIDA[:2]),"Salida ocupada")
    if not PRUEBA:
        return
    antes,despues = verificar(original),verificar(nuevo)
    cambios = [k for k,v in antes["tramos"].items() if v!=despues["tramos"][k]]
    exigir(set(cambios)==set(TRAMOS) and all(despues["tramos"][k]["resultado"]=="Eje"
                                              for k in TRAMOS),"Regresión "+str(cambios))
    t = {r["id"]:r["xy"] for r in json.loads((ROOT/"explora/pruebas/tramos-b01.json").read_bytes())}
    ruta = t[TRAMOS[0]]+t[TRAMOS[1]][1:]+t[TRAMOS[2]][1:]
    controles = [caminar(original,r) for r in (ruta,ruta[::-1])]
    marcha = [caminar(nuevo,r) for r in (ruta,ruta[::-1])]
    exigir(all(r["estado"]!="Completo" for r in controles),"Bloqueos no reproducidos")
    exigir(all(r["estado"]=="Completo" and r["error"]<1e-8 for r in marcha),"Marcha incompleta")
    laterales = [caminar(nuevo,[(x,320.25),(x,y)]) for x in (24,25,26.5) for y in (318,323)]
    exigir(all(r["estado"]=="Paso recortado" and r["metros"]>.5 for r in laterales),"Jambas")
    informe = dict(antes=antes["resumen"],despues=despues["resumen"],cambios=cambios,
                   triangulos=len(b),celdas=len(x),control=controles,marcha=marcha,laterales=laterales,
                   ruta=ruta)
    (Path(PRUEBA)/"regresion.json").write_text(json.dumps(informe,indent=2),"utf8")


def capturar(p,op):
    import bpy
    from mathutils import Vector
    salida = Path(PRUEBA)
    ventana = bpy.context.window
    informe = json.loads((salida/"regresion.json").read_bytes())

    def tecla(tipo,valor="PRESS"):
        return op.modal(bpy.context,SimpleNamespace(type=tipo,value=valor,is_repeat=False))

    def foto(nombre):
        with bpy.context.temp_override(window=ventana,area=op.area):
            exigir(bpy.ops.screen.screenshot_area(filepath=str(salida/(nombre+".png")))=={"FINISHED"},nombre)

    def pasos():
        yield .8
        escena = ventana.scene
        deps = bpy.context.evaluated_depsgraph_get()
        # Barrido a tres alturas en los bordes de todas las filas liberadas.
        n = 0
        for y in [319.375+i*.125 for i in range(17)]:
            for z in (4.28,5.50,5.96):
                hit,pt,_,_,obj,_ = escena.ray_cast(deps,Vector((22.8,y,z)),Vector((1,0,0)),distance=5.6)
                exigir(not hit,f"Intersección {obj} {pt}")
                n += 1
        for x in (24,25,26.5):
            for signo in (-1,1):
                hit,pt,_,_,obj,_ = escena.ray_cast(deps,Vector((x,320.25,5.50)),Vector((0,signo,0)),distance=3)
                exigir(hit and obj.name=="Casas" and not p.calles.libre(x,pt.y),"Falta lateral")
        # Avanzar con el operador real, un paso de hasta 5 cm por actualización.
        resultados = []
        for sentido in (1,-1):
            eje = informe["ruta"][::sentido]
            op.x,op.y = eje[0]
            op.pitch = .08
            op.mover(0)
            numero = 0
            for u,v in eje[1:]:
                op.angulo = atan2(u-op.x,op.y-v)
                while (r:=dist((op.x,op.y),(u,v)))>1e-8:
                    paso = min(.05,r)
                    tecla("W")
                    op.mover(paso/1.8)
                    tecla("W","RELEASE")
                    exigir(abs(r-dist((op.x,op.y),(u,v))-paso)<1e-8,"Movimiento interrumpido")
                    numero += 1
                    if numero%10==0:
                        yield .012
            resultados.append(dict(pasos=numero,final=[op.x,op.y]))
        for nombre,x,y,giro,inclinacion in [
                ("sant-antoni",16.5,320.25,pi/2,.27),("boveda",24.1,320.25,pi/2,.31),
                ("placa-llarga",31.15,320.25,-pi/2,.12),("intradós",26.85,320.25,-pi/2,.36)]:
            exigir(p.calles.libre(x,y),"Vista ocupada "+nombre)
            op.x,op.y,op.angulo,op.pitch = x,y,giro,inclinacion
            op.mover(0)
            yield .45
            foto(nombre)
        tecla("HOME")
        exigir((op.x,op.y,op.angulo)==SALIDA and tecla("ESC")=={"FINISHED"},"Inicio y salida")
        informe.update(version=bpy.app.version_string,barridos=n,operador=resultados,salida="FINISHED")
        (salida/"control.json").write_text(json.dumps(informe,indent=2),"utf8")
        yield .15

    it = pasos()
    def tick():
        try:
            return next(it)
        except StopIteration:
            pass
        except Exception:
            (salida/"error.txt").write_text(traceback.format_exc(),"utf8")
        bpy.ops.wm.quit_blender()
    bpy.app.timers.register(tick,first_interval=.5)


def en_blender():
    import paseo_b01 as p
    p.lugares[0] = dict(lot="B01",name="Pont del Nin · Ensayo",walk=SALIDA)
    rotulo_original = p.rotulo
    def rotulo(x,y,texto,*args):
        if "PRUEBA DE ESCRITORIO" in texto:
            texto = "B01    /    PONT DEL NIN    ·    MEDIDAS ESTIMADAS"
        rotulo_original(x,y,texto.replace("Inicio  Vila","Inicio  Pont"),*args)
    p.rotulo = rotulo
    if PRUEBA:
        p.ensayo = Path(PRUEBA)
        p.pruebas = lambda op: capturar(p,op)


def probar():
    import win32service,win32process,win32event,win32job,win32api,win32con
    from PIL import Image
    carpeta = DESTINO/("pont-b01-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    carpeta.mkdir()
    print(carpeta,flush=True)
    escritorio = win32service.CreateDesktop(carpeta.name,0,0xC7,None)
    job = win32job.CreateJobObject(None,carpeta.name+"_job")
    try:
        si = win32process.STARTUPINFO()
        si.lpDesktop = carpeta.name
        si.dwFlags = win32con.STARTF_USESHOWWINDOW
        si.wShowWindow = win32con.SW_HIDE
        entorno = dict(os.environ,PONT_PRUEBAS=str(carpeta),TEMP=str(carpeta),TMP=str(carpeta))
        cmd = f'cmd.exe /d /c ""{ROOT / "Pasear Pont B01.cmd"}" > consola.txt 2>&1"'
        proc,hilo,_,_ = win32process.CreateProcess(os.environ["ComSpec"],cmd,None,None,False,
            win32con.CREATE_SUSPENDED,entorno,str(carpeta),si)
        try:
            win32job.AssignProcessToJobObject(job,proc)
        except Exception:
            win32api.TerminateProcess(proc,1)
            raise
        win32process.ResumeThread(hilo)
        if win32event.WaitForSingleObject(proc,180000)!=win32event.WAIT_OBJECT_0:
            win32job.TerminateJobObject(job,1)
            raise TimeoutError("Tiempo de prueba agotado")
        exigir(win32process.GetExitCodeProcess(proc)==0,"Revisar consola.txt")
    finally:
        job.Close()
        escritorio.CloseDesktop()
    if (carpeta/"error.txt").exists():
        raise RuntimeError((carpeta/"error.txt").read_text("utf8"))
    informe = json.loads((carpeta/"control.json").read_bytes())
    exigir(informe["salida"]=="FINISHED","Ensayo incompleto")
    previa = Image.new("RGB",(1600,1000))
    for i,nombre in enumerate(("sant-antoni","placa-llarga","boveda","intradós")):
        with Image.open(carpeta/(nombre+".png")) as vista:
            w,h = vista.size
            rect = vista.crop((w//2-int(h*.80),0,w//2+int(h*.80),h))
            previa.paste(rect.resize((800,500),Image.Resampling.LANCZOS),((i%2)*800,(i//2)*500))
    previa.save(carpeta/"previa.jpg",quality=93)
    print(informe)


def main():
    DESTINO.mkdir(exist_ok=True,parents=True)
    if sys.argv[1:]==["--probar"]:
        return probar()
    from preparar_paseo_b01 import preparar,BLENDER
    os.environ.pop("B01_ENSAYO",None)
    with tempfile.TemporaryDirectory(prefix="pont-",dir=DESTINO) as carpeta:
        preparar(Path(carpeta))
        modificar(Path(carpeta))
        entorno = dict(os.environ,TEMP=carpeta,TMP=carpeta,BLENDER_USER_CONFIG=carpeta)
        subprocess.run([str(BLENDER),"--factory-startup","-Y","--python-exit-code","1",
                        "-P",str(Path(__file__).resolve()),"--",carpeta],
                       check=True,cwd=ROOT,env=entorno)


if __name__=="__main__":
    if "--" in sys.argv and "bpy" in sys.modules:
        en_blender()
    else:
        main()
