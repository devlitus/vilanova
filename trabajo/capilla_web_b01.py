"""Reconstruye el alzado de A-62 solo en una copia web de Explora."""
import argparse
import base64
import gzip
import hashlib
import json
import struct
import sys
from math import cos, sin, pi
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRUEBAS = ROOT / "explora/pruebas"
sys.path.insert(0, str(ROOT / "app/proyecto/geodatos/lib"))
import numpy as np
import shapely as sh

# La malla no tiene identificadores de finca. Invalidar la selección de caras
# si cambia el GLB, aunque otros datos del paquete (como el paso) sí varíen.
GLB = "ab702b8798972c76d3142995bb0a9534e753c7fe4621815dd3ecf7fb9e4d1ea6"
NORTE, SUR = np.array([[44.091, -36.829], [47.271, -44.955]])
ANCHO = np.linalg.norm(SUR-NORTE)
EJE = (SUR-NORTE)/ANCHO
CALLE = np.array([EJE[1], -EJE[0]])
CENTRO = (NORTE+SUR)/2
SUELO = -1.138


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def fachada():
    # Coordenadas locales (derecha, altura sobre la acera, vuelo hacia calle).
    caras, tonos = [], []

    def tri(a, b, c, tono):
        caras.append((a, b, c))
        tonos.append(tuple(bytes.fromhex(tono)))

    def prisma(poligono, fondo, frente, tono, lateral=None):
        if not isinstance(poligono, sh.Polygon):
            poligono = sh.Polygon(poligono)
        exigir(poligono.is_valid and poligono.area > 0, "Contorno incorrecto")
        for t in sh.get_parts(sh.constrained_delaunay_triangles(poligono)):
            a, b, c = list(sh.orient_polygons(t).exterior.coords)[:3]
            tri((*a, frente), (*b, frente), (*c, frente), tono)
            tri((*a, fondo), (*c, fondo), (*b, fondo), tono)
        for aro in sh.get_rings(sh.orient_polygons(poligono)):
            for a, b in zip(aro.coords, list(aro.coords)[1:]):
                tri((*a, frente), (*a, fondo), (*b, fondo), lateral or tono)
                tri((*a, frente), (*b, fondo), (*b, frente), lateral or tono)

    def caja(x, ancho, z0, z1, fondo, frente, tono):
        prisma(sh.box(x-ancho/2, z0, x+ancho/2, z1), fondo, frente, tono)

    def arco(z, radio, n=32, angulo=pi):
        return [(radio*cos(a), z+radio*sin(a)) for a in np.linspace(0, angulo, n+1)]

    def circulo(z, radio):
        return arco(z, radio, 48, 2*pi)[:-1]

    def anillo(z, interior, exterior, fondo, frente, tono):
        prisma(sh.Polygon(circulo(z, exterior), [circulo(z, interior)]),
               fondo, frente, tono, "94745b")

    w, alero, cima = ANCHO/2, 9.033-SUELO, 11.72
    r, imposta, franja, ojo = .89, 2.45, 3.48, 7.30
    hueco = sh.Polygon([(r, -.6), *arco(imposta, r), (-r, -.6)])
    pared = sh.box(-w, -.5, w, franja).difference(hueco)
    prisma(pared, -.22, .025, "d7785a", "9e614b")
    hastial = [(-w, franja), (w, franja), (w, alero), (0, cima), (-w, alero)]
    prisma(sh.Polygon(hastial, [circulo(ojo, .57), circulo(10.77, .16)]),
           -.22, .025, "f0d7b1", "ac8b70")
    for lado in (-1, 1):
        # Jambas, basas y cubrejuntas de la portada.
        caja(lado*(r+.128), .26, .43, imposta, -.185, .091, "d6b898")
        caja(lado*(r+.145), .30, -.15, .46, -.19, .123, "93806a")
        caja(lado*(r+.145), .31, .45, .51, -.18, .133, "b69b80")
        # Alero de ladrillo, con hilada de teja encima.
        for z, h, vuelo, tono in [(-.09, .11, .13, "976148"), (.02, .09, .18, "bf7850")]:
            prisma([(0, cima+z), (lado*w, alero+z), (lado*w, alero+z+h),
                    (0, cima+z+h)], -.35, vuelo, tono)
        # Tendido que asciende al pasar sobre el arco.
        linea = [(0, 3.715), (.24, 3.68), (.51, 3.555), (.81, 3.47),
                 (1.34, 3.45), (2.70, 3.42), (w, 3.47)]
        for dz in (0, .046):
            cable = [(lado*x, z+dz) for x, z in linea]
            prisma(cable+[(x, z+.032) for x, z in cable[::-1]], .093, .125, "4c4037")

    prisma(arco(imposta, r+.26)+arco(imposta, r-.002)[::-1],
           -.185, .091, "d6b898", "95735a")
    # El acceso sigue cerrado. Dos hojas de tablas a 16 cm del paramento.
    prisma(hueco, -.24, -.165, "493029")
    for i in range(-6, 6):
        a, b = i*r/6+.004, (i+1)*r/6-.004
        pieza = sh.box(a, .185, b, 3.36).intersection(hueco)
        prisma(pieza, -.166, -.15, ["79503b", "80563e", "734932"][i % 3])
    for lado in (-1, 1):
        caja(lado*.035, .066, .18, 3.33, -.152, -.127, "583a2b")
        caja(lado*.124, .055, 1.06, 1.28, -.16, -.103, "b28348")
        for z in (.36, 1.75, 2.28):
            caja(lado*.69, .38, z, z+.043, -.151, -.128, "423732")
    caja(0, 1.80, -.13, .08, -.21, .142, "968570")
    caja(0, 1.79, .08, .177, -.21, .01, "b19e88")
    anillo(ojo, .568, .91, -.105, .083, "cbab90")
    anillo(ojo, .51, .57, -.177, -.042, "78513d")
    prisma(circulo(ojo, .56), -.23, -.182, "273342")
    prisma(circulo(10.77, .17), -.23, -.18, "463b35")

    # Espadaña perforada y remate a dos aguas.
    alto = 12.57
    prisma([(-.78, 11.39), (-.46, 11.39), *arco(alto, .46)[::-1],
            (.46, 11.39), (.78, 11.39), (.78, 13.26), (0, 13.52), (-.78, 13.26)],
           -.54, -.018, "e3c6a6", "ae8664")
    for lado in (-1, 1):
        prisma([(0, 13.50), (lado*.86, 13.215), (lado*.86, 13.31), (0, 13.595)],
               -.62, .081, "b57655")
    caja(0, .98, 12.53, 12.65, -.36, -.16, "715438")
    # Perfil de revolución para la campana y su badajo.
    perfil = [(.034, 12.52), (.15, 12.45), (.19, 12.22), (.257, 12.12),
              (.257, 12.08), (.049, 12.12), (.04, 12.0), (0, 11.97)]
    def punto(a, rz):
        radio, z = rz
        return radio*cos(a), z, -.266+radio*sin(a)
    for i in range(16):
        a, b = i*pi/8, (i+1)*pi/8
        for j, (u, v) in enumerate(zip(perfil, perfil[1:])):
            tono = "bb8d53" if j in (2, 3) else "775c3c"
            tri(punto(a, u), punto(b, u), punto(a, v), tono)
            if v[0]:
                tri(punto(b, u), punto(b, v), punto(a, v), tono)

    x, z, d = np.asarray(caras).reshape(-1, 3).T
    xy = CENTRO+x[:, None]*EJE+d[:, None]*CALLE
    xyz = np.column_stack((xy[:, 0], z+SUELO, -xy[:, 1])).astype("<f4")
    a, b, c = xyz.reshape(-1, 3, 3).transpose(1, 0, 2)
    normal = np.cross(b-a, c-a)
    longitudes = np.linalg.norm(normal, axis=1)
    exigir(longitudes.min() > 1e-8, "Triángulo degenerado")
    normal /= longitudes[:, None]
    rgb = np.rint(255*(np.array(tonos)/255)**2.2).astype("u1")
    rgba = np.column_stack((rgb, np.full(len(rgb), 255, dtype="u1")))
    return {"POSITION": xyz, "NORMAL": normal.repeat(3, axis=0),
            "COLOR_0": rgba.repeat(3, axis=0)}


def sustituir(glb):
    exigir(hashlib.sha256(glb).hexdigest() == GLB, "Ha cambiado la malla de origen")
    n = struct.unpack_from("<I", glb, 12)[0]
    doc = json.loads(glb[20:20+n])
    binario = glb[28+n:]
    vistas = doc["bufferViews"]
    partes = [binario[v["byteOffset"]:v["byteOffset"]+v["byteLength"]] for v in vistas]
    sector, = [m for m in doc["meshes"] if m["name"] == "Sector_1_-1"]
    for nombre, nuevo in fachada().items():
        indice = sector["primitives"][0]["attributes"][nombre]
        acceso = doc["accessors"][indice]
        k = acceso["bufferView"]
        viejo = np.frombuffer(partes[k], nuevo.dtype).reshape(-1, nuevo.shape[1])
        # Seis triángulos del muro y 972 de carpinterías, forjados y barandas.
        conservar = np.ones(len(viejo)//3, dtype=bool)
        conservar[1751:1757] = False
        conservar[1791:2763] = False
        datos = np.concatenate((viejo[conservar.repeat(3)], nuevo))
        partes[k] = datos.tobytes()
        acceso["count"] = len(datos)
        if "min" in acceso:
            acceso.update(min=datos.min(axis=0).tolist(), max=datos.max(axis=0).tolist())
    longitud = 0
    for vista, parte in zip(vistas, partes):
        vista.update(byteOffset=longitud, byteLength=len(parte))
        longitud += len(parte)
    doc["buffers"][0]["byteLength"] = longitud
    cabecera = json.dumps(doc, separators=(",", ":")).encode()
    cabecera += b" "*(-len(cabecera) % 4)
    print("A-62, triángulos nuevos", len(nuevo)//3)
    return (struct.pack("<4sIII4s", b"glTF", 2, 28+len(cabecera)+longitud, len(cabecera), b"JSON")
            + cabecera + struct.pack("<I4s", longitud, b"BIN\0") + b"".join(partes))


def leer(texto):
    clave, meta, blob = json.loads("[" + texto.strip().removeprefix("window.pack(").removesuffix(")") + "]")
    raw = gzip.decompress(base64.b64decode(blob))
    datos, offset = {}, 0
    for nombre, longitud in meta:
        datos[nombre] = raw[offset:offset+longitud]
        offset += (longitud+3) & ~3
    exigir(offset == len(raw) and len(datos) == len(meta), "Paquete incompleto")
    return clave, datos


def aplicar(datos, origen=None):
    ruta = (Path(datos) / "base.js").resolve()
    exigir(PRUEBAS.resolve() in ruta.parents, "Solo se admiten copias bajo explora/pruebas")
    clave, partes = leer((origen or ruta).read_text("utf8"))
    exigir(clave == "base", "Aplicar antes de cambiar el nombre del paquete")
    partes["centro"] = sustituir(partes["centro"])
    meta = [[nombre, len(parte)] for nombre, parte in partes.items()]
    raw = b"".join(p + bytes(-len(p) % 4) for p in partes.values())
    blob = base64.b64encode(gzip.compress(raw, 6, mtime=0)).decode()
    texto = 'window.pack("base",'+json.dumps(meta)+',"'+blob+'")'
    exigir(leer(texto) == (clave, partes), "Paquete de salida distinto")
    ruta.parent.mkdir(exist_ok=True, parents=True)
    copia = ruta.with_suffix(".capilla.tmp")
    with copia.open("x", encoding="utf8") as salida:
        salida.write(texto)
    copia.replace(ruta)
    print(ruta, hashlib.sha256(ruta.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path, help="Carpeta de datos de una copia local ya preparada")
    args = parser.parse_args()
    if args.datos:
        aplicar(args.datos)
    else:
        aplicar(PRUEBAS/"capilla-web-b01/datos", ROOT/"explora/datos/base.js")
