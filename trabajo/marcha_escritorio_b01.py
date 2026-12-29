"""Prueba de marcha B01 en Blender sin interfaz. Véase Marcha-escritorio-B01.md."""

import csv
import hashlib
import json
import sys
from collections import Counter, deque
from math import atan2, dist, isfinite
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
PRUEBAS = ROOT / "explora/pruebas"
PASO = 1.8 * .025
TOL = 1e-8


def comprobar(ok, mensaje):
    if not ok:
        raise ValueError(mensaje)


def controlador():
    import bpy

    comprobar(bpy.app.background and Path(bpy.data.filepath).samefile(ROOT / "Vilanova - Paseo.blend"),
              "Abrir el paseo central en segundo plano.")
    fuente = bpy.data.texts["Pasear.py"].as_string()
    comprobar(fuente == (ROOT / "trabajo/paseo.py").read_text("utf-8"), "Revisar el controlador de la escena")
    # Cargar las definiciones sin registrar el operador ni su temporizador.
    espacio = {"__name__": "prueba_b01"}
    exec(compile(fuente, "Pasear.py", "exec"), espacio)
    comprobar(espacio["grid"] == (ROOT / "trabajo/walk.bin").read_bytes(), "Revisar la rejilla de la escena")
    # move también anima el avatar y la cámara. Separar esas salidas para que los
    # ensayos no modifiquen transformaciones de la escena ni soliciten redibujado.
    nombres = ["Paseo", "Paseante", *(f"{parte}{i}" for parte in ("Pierna", "Rodilla", "Brazo") for i in (-1, 1))]
    comprobar(all(nombre in espacio["O"] for nombre in nombres), "Faltan objetos del paseo")
    espacio["O"] = {nombre: SimpleNamespace(rotation_euler=SimpleNamespace(), hide_viewport=False,
                                            children_recursive=[]) for nombre in nombres}
    print("Mapa", hashlib.sha256(espacio["grid"]).hexdigest(), flush=True)
    return SimpleNamespace(**espacio)


def recorte(linea):
    # Intersección de cada segmento con el cuadrado cerrado de la cartografía central.
    if all(max(abs(x), abs(y)) <= 250 for x, y in linea):
        return "Dentro"
    for a, b in zip(linea, linea[1:]):
        lo, hi = 0, 1
        for u, v in zip(a, b):
            if u == v:
                if abs(u) > 250:
                    hi = -1
                continue
            ini, fin = sorted(((-250 - u) / (v - u), (250 - u) / (v - u)))
            lo, hi = max(lo, ini), min(hi, fin)
        if lo <= hi:
            return "Parcial"
    return "Fuera"


def caminar(ctrl, linea):
    # No hay área de vista 3D en segundo plano.
    area = SimpleNamespace(spaces=SimpleNamespace(active=SimpleNamespace(region_3d=SimpleNamespace())),
                           tag_redraw=lambda: None)
    p = SimpleNamespace(x=linea[0][0], y=linea[0][1], area=area, eye=False,
                        keys={"W"}, pitch=-.065, phase=0, power=0)
    pasos = golpes = 0
    metros = 0.
    primera = ("", "")

    def terminar(estado):
        return dict(Estado=estado, Pasos=pasos, Colisiones=golpes, Metros=round(metros, 6),
                    Xchoque=primera[0], Ychoque=primera[1], Xfinal=p.x, Yfinal=p.y,
                    Error_m=dist((p.x, p.y), linea[-1]))

    if not ctrl.free(p.x, p.y):
        return terminar("Origen ocupado" if max(abs(p.x), abs(p.y)) < 248 else "Origen fuera")
    for x, y in linea[1:]:
        while (resto := dist((p.x, p.y), (x, y))) > TOL:
            antes = p.x, p.y
            p.a = atan2(x - p.x, p.y - y)
            paso = min(PASO, resto)
            ctrl.Paseo.move(p, paso / 1.8)
            avance = dist(antes, (p.x, p.y))
            comprobar(ctrl.free(p.x, p.y) and avance <= paso + 1e-10, "Posición inválida")
            pasos += 1
            metros += avance
            if avance < paso - 1e-10:
                if not golpes:
                    primera = antes
                golpes += 1
            if avance < 1e-10 or dist((p.x, p.y), (x, y)) >= resto:
                return terminar("Bloqueado")
    return terminar("Deslizamiento" if golpes else "Directo")


def anillo_b01():
    atlas = json.loads((ROOT / "atlas/datos/atlas.json").read_bytes())
    anillo, = atlas["zones"]["B01"]["rings"]
    ox, oy = atlas["origin"]
    u, v = atlas["inv"]
    return [tuple((x - ox) * u[i] + (y - oy) * v[i] for i in range(2)) for x, y in anillo]


def interior(x, y, anillo):
    dentro = False
    for (a, b), (c, d) in zip(anillo, anillo[1:] + anillo[:1]):
        if (b > y) != (d > y) and x < a + (c - a) * (y - b) / (d - b):
            dentro = not dentro
    return dentro


def distancia(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1)
    t = min(1, max(0, t))
    return dist(p, (a[0] + t * dx, a[1] + t * dy))


def desvio(ctrl, linea, anillo, radio):
    # Conservar los dos extremos. La rejilla solo aporta puntos intermedios.
    def nodo(p):
        # Junto al perímetro el nodo redondeado puede caer en otro barrio.
        x, y = (round(z * 4) / 4 for z in p)
        vecinos = [(x + i / 4, y + j / 4) for i in range(-2, 3) for j in range(-2, 3)]
        for q in sorted(vecinos, key=lambda q: dist(p, q)):
            if dist(p, q) <= .51 and valido(q) and all(
                    caminar(ctrl, enlace)["Estado"] == "Directo" for enlace in ([p, q], [q, p])):
                return q

    def valido(p):
        return (ctrl.free(*p) and interior(*p, anillo)
                and any(distancia(p, a, b) <= radio for a, b in zip(linea, linea[1:])))

    inicio, fin = nodo(linea[0]), nodo(linea[-1])
    if inicio is None or fin is None:
        return None
    cola = deque([inicio])
    previo = {inicio: None}
    while cola:
        p = x, y = cola.popleft()
        if p == fin:
            ruta = []
            while p is not None:
                if len(ruta) > 1 and any(p[i] == ruta[-1][i] == ruta[-2][i] for i in (0, 1)):
                    ruta.pop()
                ruta.append(p)
                p = previo[p]
            return [linea[0], *reversed(ruta), linea[-1]]
        for q in ((x + .25, y), (x - .25, y), (x, y + .25), (x, y - .25)):
            if q not in previo and valido(q):
                previo[q] = p
                cola.append(q)


def simular():
    ctrl = controlador()
    anillo = anillo_b01()
    tramos = json.loads((PRUEBAS / "tramos-b01.json").read_bytes())
    comprobar(len(tramos) == len({t["id"] for t in tramos}) == 702, "Revisar el inventario de B01")
    filas, alternativas = [], []
    totales = Counter()
    for i, t in enumerate(tramos):
        if i % 100 == 0:
            print("Tramos comprobados", i, flush=True)
        linea = t["xy"]
        comprobar(t["lote"].startswith("B01-") and t["id"].startswith(t["lote"] + "-")
                  and len(linea) >= 2 and all(isfinite(x) and isfinite(y) for x, y in linea), t["id"])
        zona = recorte(linea)
        extremos = [int(bool(ctrl.free(*p))) for p in (linea[0], linea[-1])]

        def ensayar(ruta, prueba):
            return [dict(Tramo=t["id"], Acceso=t["acceso"], Recorte=zona, Prueba=prueba,
                         Sentido=sentido, OrigenLibre=extremos[i], DestinoLibre=extremos[1-i],
                         **caminar(ctrl, ruta if not i else ruta[::-1]))
                    for i, sentido in enumerate(("Ida", "Vuelta"))]

        pruebas = ensayar(linea, "Eje")
        if zona != "Dentro":
            resultado = zona
        elif not all(extremos):
            resultado = "Extremo ocupado"
        elif all(r["Estado"] == "Directo" for r in pruebas):
            resultado = "Directo"
        else:
            resultado = "Sin desvío limpio"
            for radio in (4, 6):
                ruta = desvio(ctrl, linea, anillo, radio)
                if ruta:
                    pareja = ensayar(ruta, "Desvío")
                    if all(r["Estado"] == "Directo" for r in pareja):
                        resultado = "Desvío"
                        alternativas.append(dict(id=t["id"], radio=radio, xy=ruta))
                        pruebas.extend(pareja)
                        break
        totales[resultado] += 1
        filas.extend(dict(r, Resultado=resultado) for r in pruebas)

    comprobar(totales["Parcial"] == 16 and totales["Fuera"] == 336, "Revisar el recorte central")
    with (PRUEBAS / "marcha-escritorio-b01.csv").open("w", encoding="utf-8-sig", newline="") as f:
        tabla = csv.DictWriter(f, fieldnames=filas[0].keys(), delimiter=";")
        tabla.writeheader()
        tabla.writerows(filas)
    (PRUEBAS / "desvios-escritorio-b01.json").write_text(json.dumps(alternativas) + "\n", encoding="utf-8")
    print("Tramos", totales, "Pruebas", len(filas))
    print("Ejes completos", Counter(r["Estado"] for r in filas if r["Prueba"] == "Eje" and r["Recorte"] == "Dentro"))


def verificar():
    """Contraste independiente de los registros con los lotes y el detalle viario."""
    sys.path.insert(0, str(ROOT / "app/proyecto/geodatos/lib"))
    import numpy as np
    import shapely as sh
    from pyproj import Transformer
    from scipy.ndimage import label

    def leer_csv(nombre):
        with (PRUEBAS / nombre).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f, delimiter=";"))

    atlas = json.loads((ROOT / "atlas/datos/atlas.json").read_bytes())
    lotes = json.loads((ROOT / "atlas/datos/lotes.geojson").read_bytes())["features"]
    utm = Transformer.from_crs(4326, 25831, always_xy=True).transform
    zona = sh.union_all([sh.transform(sh.geometry.shape(f["geometry"]), utm, interleaved=False)
                         for f in lotes if f["properties"]["zona"] == "B01"])
    zona = sh.transform(zona, lambda xy: (xy - atlas["origin"]) @ atlas["inv"]).buffer(1e-6)
    caja = sh.box(-250, -250, 250, 250)
    grid = np.fromfile(ROOT / "trabajo/walk.bin", dtype=np.uint8).reshape(2001, 2001)
    grid[:9, :] = grid[-9:, :] = grid[:, :9] = grid[:, -9:] = 0
    grupos, n = label(grid)
    comprobar(n == 1 and grupos[1036, 988], "Revisar la conexión con la Vila")
    print("Celdas conectadas a la Vila", np.count_nonzero(grupos))
    tramos = json.loads((PRUEBAS / "tramos-b01.json").read_bytes())
    vias = {r["ID"]: r for r in leer_csv("detalle-tramos-b01.csv")}
    restringido = sh.union_all([sh.LineString(t["xy"]) for t in tramos if t["acceso"] == "restringido"])
    filas = leer_csv("marcha-escritorio-b01.csv")
    pruebas = {(r["Tramo"], r["Prueba"], r["Sentido"]): r for r in filas}
    rutas = json.loads((PRUEBAS / "desvios-escritorio-b01.json").read_bytes())
    desvios = {r["id"]: r["xy"] for r in rutas}
    comprobar(len(tramos) == len(vias) == 702 and len(rutas) == len(desvios)
              and len(filas) == len(pruebas) == 2 * (702 + len(rutas)), "Duplicados o registros ausentes")
    limpios = []
    for t in tramos:
        clave = t["id"]
        eje = sh.LineString(t["xy"])
        zona_eje = "Dentro" if caja.covers(eje) else "Fuera" if caja.disjoint(eje) else "Parcial"
        alternativa = desvios.pop(clave, None)
        if alternativa:
            ruta = sh.LineString(alternativa)
            comprobar(alternativa[0] == t["xy"][0] and alternativa[-1] == t["xy"][-1]
                      and zona.covers(ruta) and ruta.disjoint(restringido), clave)
        for sentido in ("Ida", "Vuelta"):
            r = pruebas.pop((clave, "Eje", sentido))
            comprobar(r["Recorte"] == zona_eje and r["Acceso"] == vias[clave]["Acceso"] == t["acceso"]
                      and (r["Resultado"] == "Desvío") == bool(alternativa), clave)
            if r["Resultado"] in ("Directo", "Desvío"):
                if alternativa:
                    r = pruebas.pop((clave, "Desvío", sentido))
                comprobar(zona_eje == "Dentro" and r["Estado"] == "Directo" and int(r["Colisiones"]) == 0
                          and float(r["Error_m"]) <= TOL and r["OrigenLibre"] == r["DestinoLibre"] == "1", clave)
                limpios.append(r)
    comprobar(not pruebas and not desvios, "Pruebas sin correspondencia")
    print("Tramos", Counter(r["Resultado"] for r in filas if r["Prueba"] == "Eje" and r["Sentido"] == "Ida"))
    print("Acceso", Counter(r["Acceso"] for r in limpios if r["Sentido"] == "Ida"))
    print("Recorridos sin colisiones", len(limpios), "Metros", round(sum(float(r["Metros"]) for r in limpios), 3))


if __name__ == "__main__":
    if "bpy" in sys.modules:
        simular()
    else:
        verificar()
