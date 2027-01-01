"""Concilia B01 con evidencias locales. Por defecto solo comprueba los resultados."""
import argparse
import base64
import csv
import gzip
import hashlib
import io
import json
import math
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app/proyecto/geodatos/lib"))
import numpy as np
import shapely as sh
from pyproj import Transformer

PRUEBAS = Path("explora/pruebas")
SEGUIMIENTO = ROOT / "atlas/Seguimiento.csv"
INFORME = ROOT / "documentacion/Cobertura-B01.md"


def comprobar(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def filas(ruta):
    with (ROOT / ruta).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def datos(ruta):
    return json.loads((ROOT / ruta).read_text(encoding="utf-8-sig"))


def indice(registros, *campos):
    resultado = {}
    for r in registros:
        clave = tuple(r[k] for k in campos)
        comprobar(all(clave), f"Falta identificador en {campos}")
        clave = clave[0] if len(clave) == 1 else clave
        comprobar(clave not in resultado, f"Duplicado en {campos}: {clave}")
        resultado[clave] = r
    return resultado


def marcha(tramos, historico, candidata):
    juego = ROOT / (PRUEBAS / "patrimonio-web-b01/candidata" if candidata else "explora")
    carpeta = "chrome-b01" if candidata else "chrome-pont-b01"
    control = datos(juego / "pruebas" / carpeta / "comparacion.json")
    def firma(nombre):
        return hashlib.sha256((juego / nombre).read_bytes()).hexdigest()
    paquetes = {f"datos/{k}-web-b01.js" for k in ("base", "barrio")}
    comprobar(control["sha256"] == firma("juego.js") and
              control["packages"] == {k: firma(k) for k in paquetes}, "Repetir la marcha con el juego actual")
    resultados = indice(control["tests"], "id", "tipo", "sense")
    cambios = indice(control["changes"], "id", "tipo", "sense")
    comprobar(len(resultados) == 1454 and resultados.keys() == historico.keys(), "Marcha incompleta")
    pont = {"B01-T2011-" + i for i in ("151043682-02", "802728494-01", "802728495-01")}
    comprobar(cambios.keys() == {(i, "Eje", s) for i in pont for s in ("Ida", "Vuelta")}, "Cambios en la red")
    for clave, t in resultados.items():
        i, tipo, sentido = clave
        anterior = historico[clave]
        if clave in cambios:
            linea = tramos[i]["xy"]
            trozos = [math.dist(a, b) for a, b in zip(linea, linea[1:])]
            comprobar(t == cambios[clave] and anterior["Estado"] != "Directo" and t["state"] == "Directo"
                      and t["hits"] == 0 and 0 <= t["jump"] < .0024
                      and t["steps"] == sum(math.ceil(d / .05) for d in trozos)
                      and abs(t["metres"] - sum(trozos)) < 1e-8, f"Marcha del Pont {clave}")
        else:
            comprobar(t["state"] == anterior["Estado"] and t["steps"] == int(anterior["Pasos"])
                      and t["hits"] == int(anterior["Pasos con colisión"])
                      and abs(t["metres"] - float(anterior["Caminado m"])) <= 1e-6
                      and abs(t["jump"] - float(anterior["Salto máx m"] or 0)) <= 1e-6, f"Marcha {clave}")
    return pont


def viario(lotes, candidata):
    tramos = indice(datos(PRUEBAS / "tramos-b01.json"), "id")
    detalle = indice(filas(PRUEBAS / "detalle-tramos-b01.csv"), "ID")
    perfiles = indice(filas(PRUEBAS / "perfiles-tramos-b01.csv"), "Tramo")
    pruebas = indice(filas(PRUEBAS / "marcha-tramos-b01.csv"), "Tramo", "Prueba", "Sentido")
    comprobar(len(tramos) == 702 and tramos.keys() == detalle.keys() == perfiles.keys(), "Ejes")
    pont = marcha(tramos, pruebas, candidata)
    comprobar(indice(datos("explora/datos/puntos.json"), "lot").keys() == lotes.keys(), "Llegadas")
    nodos = indice(filas(PRUEBAS / "nodos-b01.csv"), "ID")
    extremos = Counter()
    for nodo in nodos.values():
        ids = nodo["Tramos"].split(",")
        comprobar(len(ids) == int(nodo["Grado"]), nodo["ID"])
        comprobar({tramos[i]["lote"] for i in ids} == set(nodo["Lotes"].split(",")), nodo["ID"])
        extremos.update(ids)
        for lote in nodo["Lotes"].split(","):
            lotes[lote][nodo["Clase"]] += 1
    comprobar(extremos == Counter({i: 2 for i in tramos}), "Extremos")
    recorte = sh.box(-250, -250, 250, 250)
    for i, t in tramos.items():
        lote = t["lote"]
        cuenta = lotes[lote]
        linea = sh.LineString(t["xy"])
        cuenta["dentro" if recorte.covers(linea) else "fuera" if recorte.disjoint(linea) else "parcial"] += 1
        perfil = perfiles[i]
        resultado = perfil["Resultado"]
        comprobar(i.startswith(f"{lote}-{t['osm']}-"), i)
        fuentes = [detalle[i], perfil]
        for sentido in ("Ida", "Vuelta"):
            eje = pruebas.pop((i, "Eje", sentido))
            comprobar(eje["Estado"] == perfil[sentido], i)
            fuentes.append(eje)
            if resultado in ("Desvío", "Aproximación"):
                alternativa = pruebas.pop((i, resultado, sentido))
                comprobar(alternativa["Estado"] == "Directo", i)
                fuentes.append(alternativa)
        for r in fuentes:
            comprobar((r["Lote"], r["OSM"], r["Acceso"]) == (lote, str(t["osm"]), t["acceso"]), i)
        comprobar((resultado == "Directo") == (perfil["Ida"] == perfil["Vuelta"] == "Directo"), i)
        cuenta["tramos"] += 1
        cuenta["anterior_" + resultado] += 1
        cuenta["Directo" if i in pont else resultado] += 1
        cuenta[detalle[i]["Origen"]] += 1
    comprobar(not pruebas, "Pruebas de marcha sin correspondencia")


def rejilla(lotes):
    paseo = (ROOT / "trabajo/walk.bin").read_bytes()
    html = (ROOT / "app/Vilanova.html").read_bytes()
    paquete = html.split(b'window.assets=["', 1)[1].split(b'"', 1)[0]
    comprobar(paseo == (ROOT / "app/proyecto/modelos/paso.bin").read_bytes()
              == gzip.decompress(base64.b64decode(paquete)), "Cambió la rejilla central")
    mapa = np.frombuffer(paseo, dtype=np.uint8).reshape(2001, 2001)
    atlas = datos("atlas/datos/atlas.json")
    utm = Transformer.from_crs(4326, 25831, always_xy=True).transform
    for f in datos("atlas/datos/lotes.geojson")["features"]:
        if f["properties"]["zona"] != "B01":
            continue
        g = sh.transform(sh.geometry.shape(f["geometry"]), utm, interleaved=False)
        g = sh.transform(g, lambda xy: (xy - atlas["origin"]) @ atlas["inv"])
        a, b, c, d = np.clip(np.array(g.bounds) * 4 + 1000, 0, 2000).astype(int)
        y, x = np.nonzero(mapa[b:d+1, a:c+1])
        libres = sh.contains_xy(g, (x + a - 1000) / 4, (y + b - 1000) / 4)
        lotes[f["properties"]["id"]]["libres"] = int(libres.sum())


def edificios(lotes):
    atlas = indice((r for r in filas("atlas/datos/edificios.csv") if r["zona"] == "B01"), "ref")
    refs = {ref: "B01-" + r["tesela"] for ref, r in atlas.items()}
    tabla = indice(filas("fachadas/Frentes.csv"), "ref", "x", "y")
    def frente(r):
        return (r["ref"], r["lot"], *(float(r[k]) for k in "x y dx dy z w h n slope kind local".split()))
    web = [r for r in datos("explora/datos/frentes.json") if r["lot"].startswith("B01-")]
    comprobar(Counter(map(frente, tabla.values())) == Counter(map(frente, web)), "Frentes web")
    cantidades = Counter()
    for r in tabla.values():
        comprobar(refs[r["ref"]] == r["lot"], "Lote del frente")
        cantidades[r["ref"]] += 1
    excepciones = indice(filas("fachadas/SinModulo.csv"), "Referencia")
    revisiones = indice(filas("fachadas/Revision.csv"), "Referencia")
    comprobar(refs.keys() - cantidades.keys() == excepciones.keys(), "Excepciones sin módulo")
    for ref, lote in refs.items():
        if not cantidades[ref]:
            comprobar(lote == excepciones[ref]["Lote"] == revisiones[ref]["Lote"]
                      and revisiones[ref]["Tramos modulares"] == "0", "Dictamen sin módulo")
        lotes[lote]["fincas"] += 1
        lotes[lote]["modulares" if cantidades[ref] else "excepciones"] += 1
        lotes[lote]["frentes"] += cantidades[ref]
    cobertura = indice(filas("fachadas/Cobertura.csv"), "Lote")
    comprobar(cobertura.keys() == lotes.keys(), "Cobertura de fachadas")
    for lote, c in lotes.items():
        comprobar([c[k] for k in ("fincas", "modulares", "frentes")] ==
                  [int(cobertura[lote][k]) for k in ("Fincas del atlas", "Con fachada modular", "Frentes")], lote)
    return refs, cantidades


def patrimonio(lotes, refs, cantidades):
    portales = {(r["via"], r["numero"].replace(" ", "").upper(), r["ref"], r["tesela"])
                for r in filas("atlas/datos/direcciones.csv") if r["zona"] == "B01"}
    consultas = indice(filas(PRUEBAS / "patrimonio-b01.csv"), "Ficha A", "Via", "Portal")
    candidatas = set()
    fichas = set()
    diferencias = set()
    for (ficha, via, portal), r in consultas.items():
        if r["Resultado"] != "candidato":
            comprobar(not r["Ref"] and not r["Lote"], "Patrimonio sin candidato")
            continue
        ref = r["Ref"]
        lote = "B01-" + r["Lote"]
        comprobar((via, portal, ref, r["Lote"]) in portales
                  and int(r["Frentes"]) == cantidades[ref], "Dirección patrimonial")
        if lote != refs[ref]:
            diferencias.add((ficha, lote, refs[ref]))
        candidatas.add(ref)
        fichas.add(ficha)
        lotes[lote]["coincidencias"] += 1
    comprobar((len(consultas), len({k[0] for k in consultas}), len(fichas)) == (75, 59, 46), "Fichas")
    comprobar(diferencias == {("18", "B01-T2111", "B01-T2011"), ("52", "B01-T2010", "B01-T2110")},
              "Revisar la tesela del portal y la de la finca")
    comprobar(len(candidatas) == 48, "Cruce histórico de patrimonio")
    for ref in candidatas:
        lotes[refs[ref]]["anteriores"] += 1
    revisado = indice(datos(PRUEBAS / "accesos-revisado-b01.json"), "ref")
    catalogo = indice(datos(PRUEBAS / "accesos-catalogo-b01.json")["results"], "finca")
    comprobar(revisado.keys() == candidatas | {"3348101CF9634N"}
              and revisado["3348101CF9634N"]["fichas"] == ["A-74"], "Revisión A-74")
    comprobar({r["ref"]: ref for ref, r in catalogo.items()} == {
        "A-31": "3147801CF9634N", "A-62": "3345331CF9634N", "A-64": "3248511CF9634N",
        "A-66": "3248817CF9634N", "A-76": "3347810CF9634N"
    } and len(catalogo) == 5 and not revisado.keys() & catalogo.keys(), "Ampliación de catálogo")
    for ref, r in {**revisado, **catalogo}.items():
        lote = refs[ref]
        if ref in revisado:
            comprobar(lote == r["lote"], f"Lote patrimonial {ref}")
        for sentido in ("ida", "vuelta"):
            prueba = r.get("prueba", r)[sentido]
            comprobar(prueba["pasos"] > 0 and prueba["metros"] > 0 and prueba["choques"] == 0,
                      f"Acceso {ref} {sentido}")
        lotes[lote]["candidatas"] += 1


def pendientes(lotes, refs):
    casos = indice(filas("explora/Pendientes-B01.csv"), "Tipo", "Identificador")
    dictamen = indice(filas("explora/Dictamen-B01.csv"), "Tipo", "Identificador")
    abiertos = {k for k, r in dictamen.items() if r["Resultado"] in
                {"Pendiente", "Revisar", "Sin evidencia suficiente", "Parcial"}}
    comprobar(casos.keys() == abiertos and len(dictamen) == 83, "Casos abiertos")
    locales = indice(filas(PRUEBAS / "comercios-b01.csv"), "OSM")
    cuerpos = indice(filas("fachadas/Auditoria-cuerpos.csv"), "Cuerpo")
    muros = indice(filas("fachadas/Auditoria-muros.csv"), "OSM")
    for (tipo, i), r in casos.items():
        lote = r["Lote"]
        d = dictamen[tipo, i]
        comprobar([r[k] for k in ("Estado", "Lugar", "Lote", "Acción", "Evidencia")] ==
                  [d[k] for k in ("Resultado", "Lugar", "Lote", "Medición y decisión", "Fuente")], i)
        if tipo == "Local":
            comprobar(locales.pop(i)["Lote"] == lote, i)
        elif tipo == "Cuerpo":
            comprobar(i in cuerpos and refs[i.split("_")[0]] == lote, i)
        else:
            comprobar(tipo == "Muro" and i in muros, i)
        lotes[lote][tipo] += 1
        lotes[lote]["casos"] += 1
    comprobar(not locales, "Comercios sin conciliar")


TABLAS = [
    ("tramos", "Directo", "Desvío", "Aproximación", "Sin alternativa local", "dentro", "parcial", "fuera", "libres"),
    ("fincas", "modulares", "excepciones", "frentes", "coincidencias", "candidatas", "Cuerpo", "Local", "Muro"),
]


def tablas(lotes, total):
    for campos in TABLAS:
        for lote, c in [*lotes.items(), ("Total", total)]:
            yield "| " + lote.removeprefix("B01-") + " | " + " | ".join(str(c[k]) for k in campos) + " |"


def seguimiento(lotes, actualizar, candidata):
    original = SEGUIMIENTO.read_bytes()
    lineas = original.decode("utf-8-sig").splitlines(keepends=True)
    campos = lineas[0].strip().split(";")
    vistos = set()
    for n, linea in enumerate(lineas):
        if not linea.startswith("B01-"):
            continue
        r = dict(zip(campos, next(csv.reader([linea], delimiter=";")), strict=True))
        lote = r["lote"]
        c = lotes[lote]
        comprobar(lote not in vistos and int(r["edificios"]) == c["fincas"], lote)
        vistos.add(lote)
        def calles(prefijo):
            return (f"Explora simulado: {c[prefijo+'Directo']}/{c['tramos']} directos, "
                    f"{c[prefijo+'Desvío']} desvíos, "
                    f"{c[prefijo+'Aproximación'] + c[prefijo+'Sin alternativa local']} sin conexión acreditada")
        anteriores = {
            "estado": "En revisión",
            "calles": calles("anterior_"),
            "fachadas": f"{c['frentes']} frentes en {c['modulares']} fincas, {c['excepciones']} sin módulo",
            "evidencias": "../documentacion/Cobertura-B01.md",
            "fecha": "2026-12-27",
            "revision": f"Documental. {c['anteriores']} fincas candidatas a patrimonio. "
                        f"{c['dentro']} ejes completos en el recorte central",
            "incidencias": f"Registro B01: {c['Cuerpo']} cuerpos, {c['Local']} locales, {c['Muro']} muros",
        }
        cambios = {**anteriores, "calles": calles(""), "fecha": "2027-01-01",
                   "revision": f"Explora web. {c['candidatas']} fincas candidatas a patrimonio. "
                               f"{c['dentro']} ejes completos en el recorte central"}
        comprobar({k: r[k] for k in cambios} in (anteriores, cambios), f"Conservar revisión manual de {lote}")
        r.update(cambios)
        buf = io.StringIO()
        csv.DictWriter(buf, fieldnames=campos, delimiter=";", lineterminator="\r\n" if linea.endswith("\r\n") else "\n").writerow(r)
        lineas[n] = buf.getvalue()
    comprobar(vistos == lotes.keys(), "Lotes en seguimiento")
    resultado = "".join(lineas).encode("utf-8-sig" if original.startswith(b"\xef\xbb\xbf") else "utf-8")
    if resultado != original and not candidata:
        comprobar(actualizar, "El seguimiento local requiere actualización")
        with tempfile.NamedTemporaryFile(dir=SEGUIMIENTO.parent, delete=False) as salida:
            temporal = Path(salida.name)
            salida.write(resultado)
        try:
            comprobar(SEGUIMIENTO.read_bytes() == original, "El seguimiento ha cambiado durante la lectura")
            temporal.replace(SEGUIMIENTO)
        finally:
            temporal.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--actualizar", action="store_true", help="Actualizar solo las filas B01 tras instalar")
    modo.add_argument("--candidata", action="store_true", help="Comprobar la copia de prueba sin escribir")
    args = parser.parse_args()
    atlas = indice((r for r in filas("atlas/datos/lotes.csv") if r["zona"] == "B01"), "id")
    lotes = {lote: Counter() for lote in sorted(atlas)}
    comprobar(len(lotes) == 13, "Lotes")
    viario(lotes, args.candidata)
    rejilla(lotes)
    refs, cantidades = edificios(lotes)
    patrimonio(lotes, refs, cantidades)
    pendientes(lotes, refs)
    total = sum(lotes.values(), Counter())
    comprobar(all(c["fincas"] == int(atlas[k]["edificios"]) for k, c in lotes.items()), "Fincas")
    comprobar(sum(c["libres"] > 0 for c in lotes.values()) == 8, "Solape central")
    comprobar((total["cruce"], total["adicional"], total["juego"]) == (209, 8, 694), "Red")
    contenido = list(tablas(lotes, total))
    print("\n".join(contenido))
    informe = INFORME.read_text(encoding="utf-8").splitlines()
    comprobar([linea for linea in informe if linea.startswith(("| T1", "| T2", "| Total |"))] == contenido,
              "Las tablas del informe difieren de los controles")
    seguimiento(lotes, args.actualizar, args.candidata)
    print("B01: candidata comprobada sin escribir." if args.candidata else
          "B01: tablas y seguimiento conciliados. Revisión abierta.")


if __name__ == "__main__":
    main()
