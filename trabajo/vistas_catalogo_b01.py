"""Revisión de los cinco frentes desde Pasear B01.cmd. Ver preparar_paseo_b01.py --catalogo."""
import json
from math import atan2, dist
from pathlib import Path

FICHAS = {"A-31": "Teatre Principal", "A-62": "Capella de Sant Sebastià",
          "A-64": "Can Jenaro Ferrer i Vidal", "A-66": "Casa Escofet", "A-76": "Casa Boix"}


def recorrer(op, calles, ruta):
    if dist((op.x, op.y), ruta[0]) > 1e-7:
        raise RuntimeError("Inicio incorrecto")
    op.teclas.add("W")
    metros = 0
    try:
        for x, y in ruta[1:]:
            op.angulo = atan2(x-op.x, op.y-y)
            while (resto := dist((op.x, op.y), (x, y))) > 1e-8:
                paso = min(.15, resto)
                op.mover(paso/1.8)
                if not calles.libre(op.x, op.y) or dist((op.x, op.y), (x, y)) > resto-paso+1e-8:
                    raise RuntimeError(f"Paso recortado en {op.x}, {op.y}")
                metros += paso
    finally:
        op.teclas.clear()
    return metros


def revisar(op, calles, informe, foto):
    import bpy
    from mathutils import Vector

    fuente = Path(__file__).resolve().parents[1] / "explora/pruebas/accesos-catalogo-b01.json"
    rutas = json.loads(fuente.read_bytes())["results"]
    if [r["ref"] for r in rutas] != list(FICHAS):
        raise RuntimeError("Revisar la selección de fincas")
    for r in rutas:
        ref = r["ref"]
        x, y = r["frente"]
        cerca = r["parada"]
        lejos = [v+(v-u)/dist(cerca, r["frente"]) for v, u in zip(cerca, r["frente"])]
        ida = recorrer(op, calles, r["xy"])
        p = dict(ref=ref, finca=r["finca"], ida=ida, vistas={})
        for toma, parada, pitch, giro in [("frente", cerca, 0, 0),
                                          ("alto", lejos, .72, 0),
                                          ("lateral", lejos, .24, .69)]:
            if toma == "alto":
                p["retroceso"] = recorrer(op, calles, [cerca, lejos])
            op.angulo = atan2(x-op.x, op.y-y)+giro
            op.pitch = pitch
            op.mover(0)
            yield .45
            matriz = op.area.spaces.active.region_3d.view_matrix.inverted()
            ojo = matriz.translation
            direccion = matriz.to_3x3() @ Vector((0, 0, -1))
            if dist(ojo, (*parada, calles.altura(*parada)+1.63)) > .001:
                raise RuntimeError("Cámara desplazada " + ref)
            hit, punto, _, _, obj, _ = bpy.context.scene.ray_cast(
                bpy.context.evaluated_depsgraph_get(), ojo, direccion, distance=30)
            vista = dict(ojo=list(ojo), direccion=list(direccion))
            if hit:
                vista.update(malla=obj.data.name, impacto=list(punto), distancia=dist(ojo, punto))
            p["vistas"][toma] = vista
            foto(ref+"-"+toma)
        recorrer(op, calles, [lejos, cerca])
        p["vuelta"] = recorrer(op, calles, r["xy"][::-1])
        for sentido in ("ida", "vuelta"):
            if abs(p[sentido]-r[sentido]["metros"]) > 1e-6:
                raise RuntimeError("Longitud incorrecta " + ref)
        informe["puntos"].append(p)


def montar(carpeta, informe):
    from PIL import Image, ImageDraw, ImageFont

    if informe["salida"] != "FINISHED" or [p["ref"] for p in informe["puntos"]] != list(FICHAS):
        raise RuntimeError("Ensayo incompleto")
    hoja = Image.new("RGB", (1096, 990), "#0b262d")
    texto = ImageDraw.Draw(hoja)
    letra = ImageFont.truetype("segoeui.ttf", 17)
    for i, p in enumerate(informe["puntos"]):
        ref = p["ref"]
        y = 198*i
        texto.text((12, y+3), ref+"    "+FICHAS[ref], fill="#eaffef", font=letra)
        for j, toma in enumerate(("frente", "alto", "lateral")):
            with Image.open(carpeta / f"{ref}-{toma}.png") as im:
                im.thumbnail((352, 158), Image.Resampling.LANCZOS)
                hoja.paste(im, (12+360*j+(352-im.width)//2, y+32))
    hoja.save(carpeta / "catalogo.jpg", quality=93)
    print(json.dumps(informe, ensure_ascii=False))
