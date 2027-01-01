"""Prepara exclusivamente Centrevila en una carpeta temporal. No guarda escenas."""
import base64
import gzip
import json
import os
import struct
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATOS = ROOT / "explora/datos"
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
sys.path.insert(0, str(ROOT / "app/proyecto/geodatos/lib"))
import numpy as np
import shapely as sh
from scipy.ndimage import map_coordinates
from marcha_escritorio_b01 import PRUEBAS, anillo_b01, comprobar

# Se usan las funciones de la entrega para que las terrazas y obstáculos coincidan.
STREETS = """
import {gunzipSync} from 'node:zlib'
import {Streets} from './explora/src/rutas.js'
import {implantar,terrazas} from './explora/src/negocios.js'
import frentes from './explora/datos/frentes.json' with {type:'json'}
let calles
globalThis.window={pack(id,meta,s){
 const bin=gunzipSync(Buffer.from(s,'base64'))
 let off=0
 calles=new Streets(meta.map(([,len])=>{
    const inicio=bin.byteOffset+off
    off+=(len+3)&~3
    return bin.buffer.slice(inicio,inicio+len)
 }))
}}
await import('./explora/datos/negocios.js')
await import('./explora/datos/base.js')
const {franja,todos,especiales}=implantar(frentes,window.negocios,calles)
const fachadas=frentes.filter(f=>f.lot.startsWith('B01-')&&!especiales.has(f)).map(f=>
 ({...f,comercio:franja.has(f),portal:franja.get(f)?.portal}))
const mesas=terrazas(window.negocios).map(o=>({...o,tipo:'terrassa',z:calles.height(o.x,o.y)+.036}))
process.stdout.write(calles.data)
process.stdout.write(JSON.stringify({fachadas,locales:[...todos,...mesas]}))
"""


def partes(nombre):
    texto = (DATOS / (nombre + ".js")).read_text("utf8")
    clave, meta, blob = json.loads("[" + texto.removeprefix("window.pack(").removesuffix(")") + "]")
    comprobar(clave == nombre, clave)
    raw = gzip.decompress(base64.b64decode(blob))
    offset = 0
    for key, n, *info in meta:
        if nombre == "base":
            yield key, raw[offset:offset+n]
            offset += n
        else:
            m, clase = info
            comprobar(clase == 1, key)
            v = np.frombuffer(raw, "<f4", n*3, offset).reshape(-1, 3)
            f = np.frombuffer(raw, "<u4", m*3, offset+12*n).reshape(-1, 3)
            c = np.frombuffer(raw, "u1", m*3, offset+12*n+12*m).reshape(-1, 3)
            yield key, (v[:, [0, 2, 1]] * np.array([1, -1, 1], "f"), f, c)
            offset += n*12 + m*15
        offset = (offset+3) & ~3
    comprobar(offset == len(raw), "Paquete incompleto")


def centro(glb):
    # GLB original de Explora. No se cargan paquetes de estudios de plazas.
    n = struct.unpack_from("<I", glb, 12)[0]
    doc = json.loads(glb[20:20+n])

    def leer(indice, tipo, columnas):
        a = doc["accessors"][indice]
        pos = doc["bufferViews"][a["bufferView"]]["byteOffset"]
        return np.frombuffer(glb, tipo, a["count"]*columnas, 28+n+pos).reshape(-1, columnas)

    for mesh in doc["meshes"]:
        attr = mesh["primitives"][0]["attributes"]
        v = leer(attr["POSITION"], "<f4", 3)
        color = leer(attr["COLOR_0"], "u1", 4)[::3, :3]
        yield mesh["name"], (v[:, [0, 2, 1]] * np.array([1, -1, 1], "f"),
                             np.arange(len(v), dtype="i").reshape(-1, 3),
                             np.rint(255*(color/255)**(1/2.2)).astype("u1"))


def altura(base, xy):
    x, y = xy.T
    z = map_coordinates(base["mdt"], [(y+250)/2, (x+600)/2], order=1, mode="nearest")
    sur = y < -250
    z[sur] = z[sur] * np.maximum(0, (y[sur]+315)/65) + map_coordinates(
        base["cotas"], [y[sur]+2080, x[sur]+360], order=1, mode="nearest", output=float)*.001
    return z


def borde(zona, base):
    # Cierre gráfico de la maqueta sobre su anillo. No modifica la rejilla.
    xy = sh.get_coordinates(sh.segmentize(zona.exterior, .5))
    z = altura(base, xy)
    capas = [-.25, .16, 1.65, 1.74, 1.80, 2.03]
    tonos = [(77,94,98),(164,178,177),(63,105,109),(228,222,193),(135,158,159)]
    v = np.concatenate([np.column_stack((xy,z+h)) for h in capas])
    n = len(xy)
    i = np.arange(n-1) + n*np.arange(len(tonos))[:,None]
    f = i.ravel()[:,None] + np.array([0,1,n+1, 0,n+1,n])
    c = np.repeat(np.array(tonos,"u1"),2*(n-1),axis=0)
    return v.astype("f"), f.reshape(-1,3).astype("i"), c


def suelo(zona, base):
    # Celdas de un metro. Los recortes del perímetro se triangulan por separado.
    y, x = np.mgrid[-294:553, -515:165]
    centro_x, centro_y = x+.5, y+.5
    dentro = sh.contains_xy(zona.buffer(-.71), centro_x, centro_y)
    borde = sh.contains_xy(zona.buffer(.71), centro_x, centro_y) & ~dentro
    q = np.column_stack((x[dentro], y[dentro]))
    esquinas = np.array([[0, 0], [1, 0], [1, 1], [0, 1]])
    # Subdividir solo donde el raster de pavimento cambia dentro del metro.
    # Las alturas en las aristas siguen la misma interpolación del terreno.
    offsets = np.indices((4,4)).reshape(2,-1).T
    muestras = q[:,None,:]*4 + offsets
    px, py = muestras.transpose(2,0,1)
    materiales = base["pavimento"][np.maximum(0,1000+py),2400+px]
    mixto = (q[:,1]>=-250) & (materiales.min(axis=1)!=materiales.max(axis=1))
    cuadros = np.concatenate((q[~mixto,None,:]+esquinas,
                              (muestras[mixto].reshape(-1,1,2)+esquinas)/4))
    x, y = x[borde], y[borde]
    recortes = sh.intersection(zona, sh.box(x, y, x+1, y+1))
    tri = sh.get_parts(sh.constrained_delaunay_triangles(recortes))
    perimetro = sh.get_coordinates(sh.orient_polygons(tri)).reshape(-1, 4, 2)[:, :3]
    coords = np.concatenate((cuadros[:, [0, 1, 2]], cuadros[:, [0, 2, 3]], perimetro))
    area = np.abs(sh.area(tri)).sum() + len(q)
    comprobar(abs(area-zona.area) < 1e-4, "Superficie de suelo incompleta")
    xy, ids = np.unique(coords.reshape(-1, 2), axis=0, return_inverse=True)
    z = altura(base, xy)
    # Promediar los cuatro píxeles adyacentes para suavizar los límites de color.
    u, v = np.rint(xy*4).astype(int).T
    tonos = np.array([[197,187,165], [112,115,115], [187,168,146], [158,95,78], [227,216,193]], "i")
    color = sum(tonos[base["pavimento"][np.maximum(0,1000+v+j),2400+u+i]]
                for i in (-1,0) for j in (-1,0))//4
    color[v < -1000] = tonos[0]
    color = color.astype("u1")
    return np.column_stack((xy, z+.008)).astype("f"), ids.reshape(-1, 3).astype("i"), color


def recortes_interiores(zona):
    """Solo para el ensayo. Conservar los extremos originales y el corte geométrico."""
    from shapely.ops import substring
    cambios = {}
    for fichero, tipo in (("tramos-b01", "Eje"), ("alternativas-b01", "Desvío")):
        for r in json.loads((PRUEBAS / (fichero+".json")).read_bytes()):
            if r.get("tipo",tipo)!=tipo:
                continue
            eje = sh.LineString(r["xy"])
            if zona.covers(eje):
                continue
            dentro = eje.intersection(zona)
            comprobar(dentro.geom_type=="LineString" and not dentro.is_empty, r["id"])
            a,b = (not zona.covers(sh.Point(eje.coords[i])) for i in [0,-1])
            comprobar(a or b, "Corte intermedio "+r["id"])
            sub = substring(dentro,.001 if a else 0,dentro.length-(.001 if b else 0))
            comprobar(zona.covers(sub) and sub.length>0, "Corte incorrecto "+r["id"])
            cambios.setdefault(r["id"],{})[tipo] = dict(
                originales=[eje.coords[0],eje.coords[-1]], cortes=[dentro.coords[0],dentro.coords[-1]],
                xy=list(sub.coords), recorte_mm=1000*(eje.length-sub.length))
    return cambios


def preparar(carpeta):
    zona = sh.Polygon(anillo_b01())
    sh.prepare(zona)
    if os.getenv("B01_ENSAYO"):
        (carpeta / "recortes.json").write_text(json.dumps(recortes_interiores(zona)),"utf8")
    base = dict(partes("base"))
    for nombre, tipo, w in [("mdt", "<f4", 451), ("cotas", "<i2", 1601),
                            ("mar", "u1", 3201), ("pavimento", "u1", 3601)]:
        base[nombre] = np.frombuffer(base[nombre], tipo).reshape(-1, w)
    datos = subprocess.check_output(["node", "--input-type=module", "-e", STREETS], cwd=ROOT)
    calle = np.frombuffer(datos, "u1", 3601**2).reshape(3601, 3601)
    objetos = json.loads(datos[3601**2:])
    # Limitar las dos rejillas a los índices utilizados por el barrio. Se conserva
    # alrededor de cada celda el margen necesario para reproducir el redondeo.
    nav = dict(anillo=np.asarray(zona.exterior.coords),
               diagnostico=np.asarray(zona.buffer(.001, join_style="mitre").exterior.coords),
               paso=calle[:3211, 336:3061],
               sur=base["mar"][3570:, 490:880], mdt=base["mdt"][:404, 41:384],
               cotas=base["cotas"][1785:, 244:441])
    ancho = zona.buffer(.36)
    y, x = np.indices(nav["paso"].shape)
    nav["paso"] = nav["paso"] * sh.contains_xy(ancho, (x-2064)/4, (y-1000)/4)
    y, x = np.indices(nav["sur"].shape)
    nav["sur"] = nav["sur"] * sh.contains_xy(ancho, x/2-115, y/2-295)
    np.savez(carpeta / "paso.npz", **nav)
    modelos = {}

    def agregar(key, vfc):
        for suffix, data in zip("vfc", vfc):
            modelos[key + "/" + suffix] = data

    agregar("Suelo", suelo(zona, base))
    agregar("Perímetro", borde(zona, base))
    for nombre, elementos in [("Casas", partes("barrio")), ("Centro", centro(base["centro"]))]:
        vs, fs, cs = [], [], []
        offset = 0
        for _, (v, f, c) in elementos:
            ok = sh.contains_xy(zona, *v[:, :2].T)[f].all(axis=1)
            if not ok.any():
                continue
            ids, idx = np.unique(f[ok], return_inverse=True)
            vs.append(v[ids])
            fs.append(idx.reshape(-1, 3)+offset)
            cs.append(c[ok])
            offset += len(ids)
        agregar(nombre, tuple(map(np.concatenate, (vs, fs, cs))))
    for archivo in ("tipos", "locales", "cinema", "mobiliari"):
        for key, malla in partes(archivo):
            agregar(key, malla)
    np.savez(carpeta / "mallas.npz", **modelos)
    objetos["muebles"] = [p for p in json.loads((DATOS / "espacio.json").read_bytes()) if p["tipo"] != "banc"]
    for nombre, lista in objetos.items():
        objetos[nombre] = [o for o in lista if sh.contains_xy(zona, o["x"], o["y"])]
    objetos["lotes"] = json.loads((DATOS / "puntos.json").read_bytes())
    (carpeta / "objetos.json").write_text(json.dumps(objetos), "utf8")
    print("B01", {k: len(v) for k,v in objetos.items()}, "Suelo", len(modelos["Suelo/f"]), flush=True)


def probar(destino, catalogo=False):
    """Ejecutar el CMD en un escritorio alternativo sin cambiar el escritorio activo."""
    import win32service
    import win32process
    import win32event
    import win32job
    import win32api
    import win32con
    from PIL import Image

    carpeta = destino / ("paseo-b01-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    carpeta.mkdir()
    print(carpeta, flush=True)
    nombre = "B01_" + uuid.uuid4().hex
    escritorio = win32service.CreateDesktop(nombre, 0, 0xC7, None)
    si = win32process.STARTUPINFO()
    si.lpDesktop = nombre
    si.dwFlags = win32con.STARTF_USESHOWWINDOW
    si.wShowWindow = win32con.SW_HIDE
    entorno = dict(os.environ, B01_ENSAYO=str(carpeta), BLENDER_USER_CONFIG=str(carpeta),
                   TEMP=str(carpeta), TMP=str(carpeta))
    entorno["B01_CATALOGO"] = "1" if catalogo else "0"
    job = win32job.CreateJobObject(None, nombre + "_job")
    try:
        proceso, hilo, _, _ = win32process.CreateProcess(
            os.environ["ComSpec"], f'cmd.exe /d /c ""{ROOT / "Pasear B01.cmd"}" > consola.txt 2>&1"',
            None, None, False, win32con.CREATE_SUSPENDED, entorno, str(carpeta), si)
        try:
            win32job.AssignProcessToJobObject(job, proceso)
        except Exception:
            win32api.TerminateProcess(proceso, 1)
            raise
        win32process.ResumeThread(hilo)
        if win32event.WaitForSingleObject(proceso, 180000) != win32event.WAIT_OBJECT_0:
            win32job.TerminateJobObject(job, 1)
            raise TimeoutError("Tiempo de prueba agotado")
        comprobar(win32process.GetExitCodeProcess(proceso) == 0, "Ver consola.txt")
    finally:
        job.Close()
        escritorio.CloseDesktop()
    if (carpeta / "error.txt").exists():
        raise RuntimeError((carpeta / "error.txt").read_text("utf8"))
    informe = json.loads((carpeta / "control.json").read_bytes())
    if catalogo:
        from vistas_catalogo_b01 import montar
        return montar(carpeta, informe)
    comprobar(informe["salida"] == "FINISHED" and len(informe["puntos"]) == 13, "Revisar controles")
    for nombre in ["inicio", "mapa", "marcha", *[p[0] for p in informe["puntos"]]]:
        with Image.open(carpeta / (nombre+".png")) as imagen:
            centro = imagen.crop((imagen.width//4,imagen.height//4,imagen.width*3//4,imagen.height*3//4))
            bajo, alto = centro.convert("L").getextrema()
            comprobar(alto-bajo>40, "Captura vacía " + nombre)
    previa = Image.new("RGB",(960,416))
    for i,nombre in enumerate(["mapa","B01-T2010","B01-T1911","B01-T2111"]):
        with Image.open(carpeta / (nombre+".png")) as imagen:
            imagen.thumbnail((480,208),Image.Resampling.LANCZOS)
            previa.paste(imagen,((i%2)*480,(i//2)*208))
    previa.save(carpeta / "previa.jpg",quality=90)
    print({k:v if k!="redibujado_vila" else {a:b for a,b in v.items() if a!="intervalos_ms"}
           for k,v in informe.items()})


def main():
    destino = PRUEBAS / "lanzadores"
    destino.mkdir(exist_ok=True, parents=True)
    if sys.argv[1:] == ["--probar"]:
        return probar(destino)
    if sys.argv[1:] == ["--catalogo"]:
        return probar(destino, catalogo=True)
    with tempfile.TemporaryDirectory(prefix="b01-", dir=destino) as folder:
        carpeta = Path(folder)
        preparar(carpeta)
        cmd = [str(BLENDER), "--factory-startup", "-Y", "--python-exit-code", "1",
               "-P", "trabajo/paseo_b01.py", "--", str(carpeta)]
        # La recuperación automática de la instancia se queda con los temporales.
        entorno = dict(os.environ, TEMP=folder, TMP=folder, BLENDER_USER_CONFIG=folder)
        subprocess.run(cmd, cwd=ROOT, check=True, env=entorno)


if __name__ == "__main__":
    main()
