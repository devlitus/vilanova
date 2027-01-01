"""Copia del Pont del Nin para Explora. No instala ni modifica los datos de Blender."""
import argparse
import base64
import gzip
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np

from modelo_pont_b01 import BASE, TECHO, Z, portal

RAIZ = Path(__file__).resolve().parents[1]
EXPLORA = RAIZ / "explora"


def exigir(ok, texto):
    if not ok:
        raise ValueError(texto)


def paquete(nombre, destino, cambio):
    texto = (EXPLORA / "datos" / (nombre + ".js")).read_text("utf8")
    clave, meta, blob = json.loads("[" + texto.removeprefix("window.pack(").removesuffix(")") + "]")
    exigir(clave == nombre, clave)
    original = gzip.decompress(base64.b64decode(blob, validate=True))
    datos = cambio(meta, original)
    payload = base64.b64encode(gzip.compress(datos, compresslevel=6, mtime=0)).decode("ascii")
    js = f'window.pack("{clave}",{json.dumps(meta)},"{payload}")'
    (destino / "datos" / (nombre + ".js")).write_text(js, "utf8")


def abrir(meta, datos):
    exigir(meta[0] == ["paso", 3601**2], "Rejilla desconocida")
    paso = np.frombuffer(datos, "u1", 3601**2).reshape(3601, 3601).copy()
    # Mismo rectángulo inscrito y mismo redondeo de 25 cm que en ensayo_pont_b01.
    vano = paso[1000+1278:1000+1286, 2400+93:2400+112]
    exigir(np.count_nonzero(vano == 0) == 139, "Revisar el paso original")
    vano[:] = 1
    return paso.tobytes() + datos[paso.size:]


def sustituir(meta, datos):
    offset = 0
    nuevo = bytearray()
    cambios = 0
    xy = np.tile(np.roll(BASE, 1, axis=0), (2, 1))
    for entrada in meta:
        nombre, n, m, clase = entrada
        exigir(clase == 1, nombre)
        inicio = offset
        v = np.frombuffer(datos, "<f4", n*3, offset).reshape(-1, 3)
        f = np.frombuffer(datos, "<u4", m*3, offset+12*n).reshape(-1, 3)
        c = np.frombuffer(datos, "u1", m*3, offset+12*n+12*m).reshape(-1, 3)
        offset = (offset + n*12 + m*15 + 3) & ~3
        candidatos = np.flatnonzero((abs(v[:, 0]-xy[0, 0]) < .001) & (abs(v[:, 2]+xy[0, 1]) < .001))
        ids = [i for i in candidatos if i+8 <= n and
               np.allclose(v[i:i+8, ::2], xy*[1, -1], rtol=0, atol=.001) and
               np.allclose(v[i+4:i+8, 1], Z+TECHO, rtol=0, atol=.001)]
        if not ids:
            nuevo.extend(datos[inicio:offset])
            continue
        exigir(len(ids) == 1 and nombre.startswith("B01 "), "Revisar la parte 3")
        i = ids[0]
        caras = (f >= i) & (f < i+8)
        exigir(caras.all(axis=1).sum() == caras.any(axis=1).sum() == 10, "Revisar la huella")
        otras = ~caras.any(axis=1)
        a, b, d = portal()
        # Blender (este, norte, altura) -> Three.js (este, altura, sur).
        a = a[:, [0, 2, 1]] * np.array([1, 1, -1], "<f4")
        exigir(len(b) == 2502, "Revisar el modelo estimado")
        entrada[1:3] = [n+len(a), m-10+len(b)]
        for array in (v, a, f[otras], (b+n).astype("<u4"), c[otras], d):
            nuevo.extend(array.tobytes())
        nuevo.extend(bytes(-len(nuevo) % 4))
        cambios += 1
    exigir(cambios == 1 and offset == len(datos), "No se identificó un único cuerpo del Pont")
    return nuevo


def fachadas(destino):
    # Conservar los dos registros en el inventario. Omitir solo su instanciación genérica.
    frentes = json.loads((EXPLORA / "datos/frentes.json").read_bytes())
    bocas = [f for f in frentes if f["lot"] == "B01-T2011" and f["ref"] == "3349309CF9634N"
             and f["kind"] == 5 and 23 < f["x"] < 28 and 320.4 < f["y"] < 320.6]
    exigir(sum(f["lot"].startswith("B01-") for f in frentes) == 2074, "Inventario distinto")
    exigir(sorted((f["x"], f["y"]) for f in bocas) == [(23.5575, 320.58), (27.135, 320.4525)]
           and not any(f["local"] for f in bocas), "Revisar las dos bocas")
    fuente = (EXPLORA / "src/barrio.js").read_text("utf8")
    marca = "  const arboles=rambla({scene,ground})"
    filtro = """  // Pont del Nin, parte 3. La malla incorpora ambos frentes, de cotas estimadas.
  const pont=frentes.filter(f=>f.lot==='B01-T2011' && f.ref==='3349309CF9634N' && f.kind===5 &&
    ((f.x===23.5575 && f.y===320.58) || (f.x===27.135 && f.y===320.4525)))
  if(pont.length!==2 || pont.some(f=>comercio.franja.has(f)))throw Error('Revisar frentes del Pont del Nin')
  for(const f of pont)comercio.especiales.add(f)
"""
    exigir(fuente.count(marca) == 1 and "if(comercio.especiales.has(f))return" in fuente,
           "Revisar montaje de fachadas")
    if filtro not in fuente:
        exigir("const pont=" not in fuente, "Revisar el filtro existente del Pont")
        fuente = fuente.replace(marca, filtro+marca)
    (destino / "src/barrio.js").write_text(fuente, "utf8", newline="\n")


def compilar(destino):
    """Ensayo aislado del Pont antes de combinar con el resto de la entrega."""
    for nombre in ["base", "barrio"]:
        (destino / f"datos/{nombre}.js").replace(destino / f"datos/{nombre}-web-b01.js")
    for nombre in ["Explorar.html", "src/style.css", "datos/plano.png", "datos/puntos.json",
                   *[f"datos/{n}.js" for n in ("negocios", "P01", "tipos", "locales", "cinema", "mobiliari", "mar")]]:
        shutil.copyfile(EXPLORA / nombre, destino / nombre)
    subprocess.run(["node", "--input-type=module", "-e", """
import {build} from './app/proyecto/node_modules/esbuild/lib/main.js'
import {readFileSync} from 'node:fs'
import {dirname,join} from 'node:path'
const out=process.argv[1]
await build({entryPoints:['explora/src/main.js'],bundle:true,format:'iife',platform:'browser',minify:true,
  outfile:join(out,'juego.js'),target:'es2022',nodePaths:['app/proyecto/node_modules'],
  banner:{js:'/*'+readFileSync('app/proyecto/node_modules/three/LICENSE','utf8')+'*/'},
  plugins:[{name:'pont',setup(b){
    b.onLoad({filter:/barrio[.]js$/},args=>({
      contents:readFileSync(join(out,'src/barrio.js'),'utf8'),resolveDir:dirname(args.path)}))
    b.onLoad({filter:/modelos[.]js$/},args=>({
      contents:readFileSync(args.path,'utf8').replace("el.src='datos/'+id+'.js'",
        "el.src='datos/'+id+(['base','barrio'].includes(id)?'-web-b01':'')+'.js'"),resolveDir:dirname(args.path)}))
  }}]})
""", str(destino)], check=True, cwd=RAIZ)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", type=Path, default=EXPLORA / "pruebas/pont-web-b01")
    parser.add_argument("--compilar", action="store_true", help="Crear un ensayo autónomo sin otros cambios")
    args = parser.parse_args()
    destino = args.destino.resolve()
    exigir((EXPLORA / "pruebas").resolve() in destino.parents
           and all((destino / carpeta).resolve().parent == destino for carpeta in ["datos", "src"]),
           "Indicar una carpeta de ensayo independiente")
    for carpeta in ("datos", "src"):
        (destino / carpeta).mkdir(parents=True, exist_ok=True)
    fachadas(destino)
    paquete("base", destino, abrir)
    paquete("barrio", destino, sustituir)
    if args.compilar:
        compilar(destino)
    print("Pont del Nin · cotas estimadas · 139 celdas, 2502 triángulos y dos frentes propios", destino)
