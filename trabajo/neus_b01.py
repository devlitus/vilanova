"""Compara el umbral de les Neus en Blender y Explora, sin cambiar las rejillas."""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from math import dist
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "trabajo"))
from marcha_escritorio_b01 import caminar, comprobar, controlador


def leer(nombre):
    return json.loads((ROOT / nombre).read_bytes())


INICIO, FIN = next(t["xy"] for t in leer("explora/pruebas/tramos-b01.json")
                   if t["id"] == "B01-T2011-609995121-01")
PARADA = [b + (a - b) * .46 / dist(INICIO, FIN) for a, b in zip(INICIO, FIN)]


def escena():
    import bpy

    ctrl = controlador()
    dg = bpy.context.evaluated_depsgraph_get()
    ray = bpy.context.scene.ray_cast
    direccion = (*(b - a for a, b in zip(INICIO, FIN)), 0)
    pared = []
    for z in (.1, .45, 1.35, 1.6, 2., 4.):
        ok, punto, _, cara, objeto, _ = ray(dg, (*INICIO, z), direccion, distance=3.)
        comprobar(ok and objeto.name == "Parròquia de Sant Antoni Abat" and dist(punto[:2], FIN) < .001,
                  "Revisar el encuentro de la fachada")
        pared.append([z, objeto.name, cara, dist(punto[:2], FIN)])
    ok, suelo, _, _, objeto, _ = ray(dg, (*PARADA, 1.6), (0, 0, -1), distance=2.)
    comprobar(ok and objeto.name == "Plaça de les Neus", "Suelo exterior")
    ida = caminar(ctrl, [INICIO, FIN])
    vuelta = caminar(ctrl, [FIN, INICIO])
    comprobar((ida["Estado"], vuelta["Estado"]) == ("Bloqueado", "Origen ocupado"), "Revisar la marcha")
    plaza = next(p[:2] for p in ctrl.places if p[3] == "Plaça de les Neus")
    ruta = [plaza, INICIO, PARADA, INICIO, plaza]
    paseo = caminar(ctrl, ruta)
    comprobar(paseo["Estado"] == "Directo" and paseo["Error_m"] < 1e-8, "Revisar el retorno continuo")
    print("NEUS=" + json.dumps(dict(pared=pared, suelo=suelo.z, ida=ida, vuelta=vuelta, ruta=ruta, paseo=paseo)))


WEB = """
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {walk} from './app/proyecto/src/ciudad.js'
import {Streets} from './explora/src/rutas.js'
let juego
globalThis.window={pack(id,meta,s){
  const raw=gunzipSync(Buffer.from(s,'base64'))
  let k=0
  juego=new Streets(meta.map(([,size])=>{
    const start=raw.byteOffset+k
    k+=(size+3)&~3
    return raw.buffer.slice(start,start+size)
  }))
}}
await import('./explora/datos/negocios.js')
await import('./explora/datos/base.js')
const [a,b]=JSON.parse(readFileSync(0,'utf8'))
const p={x:a[0],y:a[1]}
let pasos=0
for(const [x,y] of [b,a]){
  if(!juego.free(x,y)) throw Error('Extremo ocupado en Explora')
  while(Math.hypot(x-p.x,y-p.y)>1e-8){
    const d=Math.min(.045,Math.hypot(x-p.x,y-p.y))
    const avance=walk(juego,p,Math.atan2(x-p.x,p.y-y),1,0,d)
    if(avance<d-1e-10 || ++pasos>100) throw Error('Revisar la marcha en Explora')
  }
}
console.log(JSON.stringify({pasos,cotas:[juego.height(...a),juego.height(...b)]}))
"""


def main():
    sys.path.insert(0, str(ROOT / "app/proyecto/geodatos/lib"))
    import numpy as np
    import shapely as sh
    from PIL import Image, ImageDraw
    from pyproj import Transformer
    from scipy.ndimage import distance_transform_edt

    osm = ET.parse(ROOT / "app/proyecto/geodatos/centro.osm")
    nodo = osm.find("node[@id='5777318152']")
    tags = {t.get("k"): t.get("v") for t in nodo.findall("tag")}
    vias = [w.get("id") for w in osm.findall("way") if w.find("nd[@ref='5777318152']") is not None]
    comprobar(tags.get("entrance") == "yes" and {"609995121", "158019152"} <= set(vias), "Nodo de entrada")
    # Repetir el redondeo del cuerpo catastral en barrio.py sobre una ventana local.
    atlas = leer("atlas/datos/atlas.json")
    cuerpo = next(f for f in leer("atlas/datos/cuerpos.geojson")["features"]
                  if f["properties"]["id"] == "3149711CF9634N_part1")
    utm = Transformer.from_crs(4326, 25831, always_xy=True).transform
    g = sh.transform(sh.geometry.shape(cuerpo["geometry"]), utm, interleaved=False)
    g = sh.transform(g, lambda xy: (xy - atlas["origin"]) @ atlas["inv"])
    imagen = Image.new("L", (201, 201))
    celda = np.rint(np.array(FIN) * 4).astype(int)
    borde = np.rint(np.array(g.exterior.coords) * 4).astype(int) - celda + 100
    ImageDraw.Draw(imagen).polygon(borde.flatten().tolist(), fill=1)
    radio = float(distance_transform_edt(np.asarray(imagen) == 0)[100, 100])
    comprobar(radio > 1.42, "Margen de la máscara de edificios de Explora")
    web = subprocess.check_output(["node", "--input-type=module", "-e", WEB], cwd=ROOT,
                                  input=json.dumps([INICIO, FIN]).encode())
    exe = "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
    salida = subprocess.check_output([exe, "--background", "--factory-startup", "-Y", "Vilanova - Paseo.blend",
                                      "--python-exit-code", "1", "-P", str(Path(__file__).resolve())], cwd=ROOT)
    datos = json.loads(salida.split(b"NEUS=")[1].splitlines()[0])
    datos.update(nodo=nodo.get("timestamp"), vias=vias, portal=tags, explora=json.loads(web),
                 distancia_cuerpo=g.distance(sh.Point(FIN)), distancia_pixeles=radio)
    texto = json.dumps(datos, ensure_ascii=False, indent=2)
    (ROOT / "explora/pruebas/neus-b01.json").write_text(texto + "\n", encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    if "bpy" in sys.modules:
        escena()
    else:
        main()
