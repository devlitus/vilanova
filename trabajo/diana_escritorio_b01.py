"""Repite en Blender el rodeo exterior de Diana por Col·legi sin guardar la escena."""

import json
import sys
from collections import Counter
from math import ceil, dist
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marcha_escritorio_b01 import PRUEBAS, TOL, caminar, comprobar, controlador


def comprobar_ruta(ctrl, ruta, referencia):
    metros = sum(dist(a, b) for a, b in zip(ruta, ruta[1:]))
    pruebas = {}
    for sentido, xy in [("ida", ruta), ("vuelta", ruta[::-1]), ("continuo", ruta + ruta[-2::-1])]:
        r = caminar(ctrl, xy)
        objetivo = metros * (2 if sentido == "continuo" else 1)
        comprobar(r["Estado"] == "Directo" and r["Error_m"] <= TOL and abs(r["Metros"] - objetivo) < 1e-6,
                  f"Revisar el recorrido {sentido} en Blender. {r}")
        if sentido != "continuo":
            comprobar(abs(metros - referencia[sentido]["metros"]) < 1e-6, "Longitud distinta de Explora")
        pruebas[sentido] = r
    return pruebas


def comprobar_geometria(ruta, bocas):
    dg = bpy.context.evaluated_depsgraph_get()
    ray = bpy.context.scene.ray_cast
    alturas = (.45, 1.35, 1.60)
    suelo, cotas = Counter(), []
    for i, (a, b) in enumerate(zip(ruta, ruta[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]
        for z in alturas:
            hit = ray(dg, (*a, z), (dx, dy, 0), distance=dist(a, b))
            comprobar(not hit[0], f"Obstáculo en segmento {i} a {z} m. {hit[4]}")
        n = ceil(dist(a, b) / .25)
        for j in range(int(i > 0), n + 1):
            pos = (a[0] + dx * j / n, a[1] + dy * j / n, 1.)
            ok, punto, _, _, objeto, _ = ray(dg, pos, (0, 0, -1), distance=2.)
            comprobar(ok, f"Falta suelo bajo {pos}")
            suelo[objeto.name] += 1
            cotas.append(punto.z)
    impactos = []
    for a, boca in zip((ruta[0], ruta[-1]), bocas, strict=True):
        x, y = boca["xy"]
        for z in alturas:
            ok, punto, _, cara, objeto, _ = ray(dg, (*a, z), (x - a[0], y - a[1], 0), distance=2.)
            comprobar(ok and objeto.name == "Edifici r9716705", f"Revisar boca {boca['nodo']}")
            impactos.append(dict(nodo=boca["nodo"], altura=z, objeto=objeto.name, cara=cara,
                                 desde_parada=dist(a, punto[:2]), al_nodo=dist(a, (x, y))))
    return dict(muestras=suelo, z_min=min(cotas), z_max=max(cotas), paredes=impactos,
                rayos_libres=(len(ruta) - 1) * len(alturas))


def main():
    ctrl = controlador()
    base = json.loads((PRUEBAS / "diana-b01.json").read_bytes())
    rodeo = base["rodeo"]
    ruta = rodeo["xy"]
    tramos = {t["id"]: t for t in json.loads((PRUEBAS / "tramos-b01.json").read_bytes())}
    accesos = [tramos[f"B01-T2009-699239568-0{i}"] for i in (1, 2, 3)]
    comprobar(all(t["acceso"] == "restringido" for t in accesos), "Revisar la clasificación de Diana")
    comprobar(all(tramos[k]["acceso"] != "restringido" for k in rodeo["tramos"].split(",")), "Revisar el rodeo")
    inicio = ruta.index(accesos[0]["xy"][0])
    fin = ruta.index(accesos[-1]["xy"][-1])
    cruces = ruta[inicio:fin+1]
    bloqueos = {}
    for t in accesos:
        pareja = [caminar(ctrl, xy) for xy in (t["xy"], t["xy"][::-1])]
        comprobar(all(r["Estado"] in ("Origen ocupado", "Bloqueado") for r in pareja), t["id"])
        bloqueos[t["id"]] = pareja
    resultado = dict(version=bpy.app.version_string, tramos=bloqueos, ruta=ruta,
                     cruces=comprobar_ruta(ctrl, cruces, rodeo["cruces"]),
                     exterior=comprobar_ruta(ctrl, ruta, rodeo["exterior"]),
                     geometria=comprobar_geometria(ruta, base["bocas"]))
    texto = json.dumps(resultado, indent=2, ensure_ascii=False)
    (PRUEBAS / "diana-escritorio-b01.json").write_text(texto + "\n", encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
