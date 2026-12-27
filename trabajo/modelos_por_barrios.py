"""Crea o comprueba el catálogo de accesos de Windows. Requiere pywin32."""
import argparse
import csv
import hashlib
import json
import os
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

import pythoncom
from win32com.shell import shell

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "documentacion"
OUT = ROOT / "Modelos 3D"
ATLAS = DOC / "fuentes/atlas01"
FORMATS = {".blend", ".glb", ".gltf", ".obj", ".fbx", ".stl", ".dae", ".ply",
           ".3ds", ".3mf", ".abc", ".usd", ".usdc", ".usda", ".usdz", ".x3d", ".wrl",
           ".3dm", ".skp", ".ifc", ".stp", ".step", ".lwo", ".max", ".c4d", ".ma", ".mb"}
BACKUP = re.compile(r"\.blend\d+$", re.IGNORECASE)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=";"))


def groups():
    inventory = {r["Ruta"]: r["SHA256"] for r in read_csv(DOC / "Inventario.csv")}
    for name in ("atlas.json", "estudios.csv"):
        if hashlib.sha256((ATLAS / name).read_bytes()).hexdigest() != inventory["atlas/datos/" + name]:
            raise ValueError(f"No coincide con el Atlas 01 registrado en Inventario.csv: {name}")
    zones = read_json(ATLAS / "atlas.json")["zones"]
    sites = {r["id"]: r for r in read_csv(ATLAS / "estudios.csv")}

    def folder_name(z):
        place = "Puerto (sector Centro este · sur)" if z == "R20" else zones[z]["name"]
        return f"{z} - {place}"

    def site(code, kind, path, suffix=""):
        item = sites[code]
        return (folder_name(item["zona"]), kind, f"{code} - {item['nombre']}{suffix}", path, item["tesela"])

    lots = {key: set() for key in zones}
    for row in read_csv(ROOT / "global/datos/alturas.csv"):
        code, tile = row["lote"].split("-")
        lots[code].add(tile)
    for code, zone in zones.items():
        if not lots[code].issubset(zone["tiles"]):
            raise ValueError(f"Hay lotes fuera de la zona {code} del atlas")
        count = len(lots[code])
        filename = ROOT / "global/zonas" / (code + ".blend")
        label = "Volúmenes provisionales" if count else "Biblioteca sin volúmenes catastrales"
        detail = f"{count} lotes" if count != 1 else "1 lote"
        yield folder_name(code), "Escena de zona", f"{code} - {zone['name']} - {label}", filename, detail

    centre = folder_name("B01")
    yield centre, "Fachadas", "Fachadas modulares", ROOT / "fachadas/Centrevila.blend", ""
    yield site("P02", "Mobiliario", ROOT / "fachadas/Mobiliari.blend", " - Farola y aparcabicis")
    yield centre, "Locales", "Escaparates y terraza", ROOT / "locales/Locals.blend", ""
    theatre = next(r for r in read_csv(ROOT / "atlas/datos/edificios.csv") if r["ref"] == "3246306CF9634N")
    yield folder_name(theatre["zona"]), "Locales", "Teatre Círcol Catòlic", ROOT / "locales/Circol.blend", theatre["tesela"]

    shared = "00 - Varios barrios"
    yield shared, "Cartografía", "Atlas municipal", ROOT / "atlas/Atlas.blend", ""
    for path in ROOT.glob("Vilanova - *.blend"):
        yield shared, "Ciudad", path.stem, path, ""
    for folder, version in (("edificios", "Original"), ("edificios/Revision02", "Revisión 02")):
        base = ROOT / folder
        for row in read_json(base / "catalogo.json"):
            code = f"E{row['id']:02}"
            mark = sites[code]
            if row["anchor"][:2] != [float(mark["X"]), float(mark["Y"])]:
                raise ValueError(f"El anclaje de {code} no coincide con el atlas")
            yield site(code, "Edificios", base / row["file"], " - " + version)
        yield shared, "Edificios", "Nueve edificios - " + version, base / "Revision.blend", ""
    plazas = ROOT / "plazas03"
    cases = {s["id"]: s for s in read_json(plazas / "datos/inventario.json")}
    for path in plazas.glob("*.blend"):
        if path.name != "NuevePlazas.blend" and (path.stem not in cases or path.stem not in sites):
            continue
        if path.name == "NuevePlazas.blend":
            yield shared, "Plazas", "Nueve plazas - Revisión 03", path, ""
        else:
            row, mark = cases[path.stem], sites[path.stem]
            if row["nombre"] != mark["nombre"] or (path.stem != "C02" and row["osm"] != mark["referencia"]):
                raise ValueError(f"La plaza no coincide con el atlas: {path}")
            yield site(path.stem, "Plazas", path, " - Revisión 03")
        test = plazas / "taller/prueba/Terreno03" / path.name
        if not test.exists():
            continue
        label = "Nueve plazas" if path.stem == "NuevePlazas" else path.stem + " - " + cases[path.stem]["nombre"]
        yield "Archivo", "Pruebas de traslado", label, test, ""
    for name in ("Eduard Maristany 2025", "Estacio bus i taxi"):
        yield site("M03", "Estación y transporte", ROOT / "carrers" / (name + ".blend"), " - " + name)
    web = ROOT / "app/proyecto/modelos"
    yield shared, "Web", "Centro - 500 × 500 m", web / "centro.glb", ""
    yield "Recursos comunes", "Web", "Paseante", web / "paseante.glb", ""
    for path in (ROOT / "respaldo").glob("*.blend"):
        yield "Archivo", "Respaldos de ciudad", path.stem, path, ""


def shortcut(path, target, check):
    def create():
        return pythoncom.CoCreateInstance(shell.CLSID_ShellLink, None,
                                         pythoncom.CLSCTX_INPROC_SERVER, shell.IID_IShellLink)
    if not check and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        item = create()
        item.SetPath(str(target))
        item.SetRelativePath(str(path), 0)
        item.QueryInterface(pythoncom.IID_IPersistFile).Save(str(path), 1)
    link = create()
    link.QueryInterface(pythoncom.IID_IPersistFile).Load(str(path))
    # Resolver sin interfaz, actualización, búsqueda ni seguimiento de otros destinos.
    link.Resolve(0, 1 | 4 | 8 | 16 | 32)
    relative = os.path.relpath(target, path.parent).encode("utf-16le")
    if (Path(link.GetPath(0)[0]) != target or link.GetArguments()
            or relative not in path.read_bytes() or not target.is_file()):
        raise ValueError(f"Acceso incorrecto: {path} → {target}")


def write_index(rows, backups, check):
    path = DOC / "Modelos-3D.md"
    stamp = datetime.now().strftime("%d/%m/%Y %H:%M")
    if check:
        stamp = path.read_text(encoding="utf-8").splitlines()[2].removeprefix("Inventario del ")
        datetime.strptime(stamp, "%d/%m/%Y %H:%M")
    formats = Counter(r[3].suffix.lower() for r in rows)
    distribution = ", ".join(f"{n} `{ext}`" for ext, n in sorted(formats.items()))
    zones = [r for r in rows if r[1] == "Escena de zona"]
    districts = sum(r[0].startswith("B") for r in zones)
    total_lots = sum(int(r[4].split()[0]) for r in zones)
    master = ROOT / "Vilanova - Global.blend"
    terrain = ("El terreno se gestiona en la [escena global](<../Vilanova - Global.blend>)."
               if master.exists() else
               "El [script de montaje](../global/taller/maestra.py) sitúa el terreno en "
               "`Vilanova - Global.blend`, ausente de la raíz en este inventario.")
    lines = [
        "# Modelos 3D por barrios", "",
        f"Inventario del {stamp}", "",
        "Abre [Modelos 3D](<../Modelos 3D/>) en el Explorador de Windows. Cada acceso abre el archivo "
        "de origen. Si guardas cambios, se aplican a ese archivo. Conserva las rutas de las bibliotecas "
        "y usa los [lanzadores del paseo](README.md) para jugar.", "",
        f"Hay {len(rows)} archivos de modelo ({distribution}), incluidas las versiones anteriores, las pruebas y los respaldos. "
        "Las copias automáticas de Blender se enumeran aparte. Los enlaces de esta página apuntan a los originales.", "",
        f"Las {len(zones)} bibliotecas de [escenas de zona](../global/zonas/) cubren {districts} barrios y "
        f"{len(zones) - districts} sectores de trabajo. Los [datos de altura](../global/datos/alturas.csv) "
        f"identifican {total_lots} lotes con volúmenes provisionales. El [constructor](../global/taller/zonas.py) "
        "conserva una biblioteca para cada zona, incluso cuando carece de lotes con volumen. "
        + terrain, "",
        "## Criterio geográfico", "",
        "Se usan los anclajes del [Atlas 01](fuentes/atlas01/estudios.csv) y los nombres de sus "
        "[zonas](fuentes/atlas01/atlas.json). El atlas consultó las capas BARRIS y BARRIS_P de "
        "[Mapes oberts](https://www.vilanova.cat/mapes-oberts) el 19 de diciembre de 2026. "
        "La fecha de edición de cada límite es desconocida. R20 es un sector de trabajo que incluye parte del puerto. "
        "Las dos fuentes locales coinciden por SHA-256 con el [inventario histórico](Inventario.csv).", "",
        "En B01 se agrupan las bibliotecas de [fachadas](../fachadas/LEEME.md) y [locales](../locales/LEEME.md) "
        "por su uso en Centrevila. La farola de cinco brazos lleva el nombre de la Plaça dels Cotxes (P02). "
        "La [propuesta de locales](../locales/propuesta027.js) sitúa el Círcol en la finca 3246306CF9634N, "
        "asignada a B01-T2010 en el [registro de edificios](../atlas/datos/edificios.csv).", "",
        "Los [edificios](Revision-edificios.md) conservan las dos versiones y sus coordenadas. "
        "Los [estudios de transporte](Referencias-estacion.md) se agrupan con la plaza M03. "
        "La asignación de C02 usa la [parcela de referencia](../plazas03/datos/C02.gml). "
        "Las [plazas](Revision-plazas.md) siguen pendientes de revisión y permanecen independientes de la ciudad.", "",
        "Las escenas de conjunto y el [centro web](Juego-web.md) abarcan varios barrios. "
        "El paseante puede usarse en cualquier zona. Las pruebas de traslado y los respaldos se guardan en Archivo.", "",
    ]
    previous = None
    for zone, kind, name, target, tile in rows:
        if zone != previous:
            if previous:
                lines.append("")
            lines += [f"## [{zone}](<../Modelos 3D/{zone}/>)", "",
                      "| Carpeta | Modelo | Tesela o lotes con volumen |", "| --- | --- | --- |"]
            previous = zone
        lines.append(f"| {kind} | [{name}](<../{target.relative_to(ROOT).as_posix()}>) | {tile or '—'} |")
    lines += ["", f"## Copias automáticas de Blender ({len(backups)})", "",
              "Se conservan en su ubicación original, sin accesos de edición.", ""]
    lines += [f"- `{path.relative_to(ROOT).as_posix()}`" for path in backups]
    lines += ["", "## Mantenimiento", "",
              "Desde la raíz, ejecuta `python trabajo/modelos_por_barrios.py --comprobar` con Python y pywin32. "
              "Sin la opción de comprobación, el script crea los accesos que falten y actualiza este índice. "
              "Las piezas nuevas sin referencia se agrupan en Pendientes de ubicación hasta cotejarlas con el atlas.", ""]
    content = "\n".join(lines)
    if not check:
        path.write_text(content, encoding="utf-8")
    if path.read_text(encoding="utf-8") != content:
        raise ValueError("El índice de modelos necesita una actualización")


def main(check):
    rows = list(groups())
    files = [p for p in ROOT.rglob("*") if (p.suffix.lower() in FORMATS or BACKUP.fullmatch(p.suffix)) and p.is_file()]
    models = {p for p in files if p.suffix.lower() in FORMATS}
    for path in models - {row[3] for row in rows}:
        rows.append(("Pendientes de ubicación", str(path.parent.relative_to(ROOT)), path.stem, path, ""))
    rows.sort(key=lambda row: (row[0] == "Archivo", row))
    catalog = {OUT / zone / kind / f"{name}{path.suffix}.lnk": path
               for zone, kind, name, path, tile in rows}
    if len(catalog) != len(rows) or len(models) != len(rows) or models != set(catalog.values()):
        raise ValueError(f"Revisar el catálogo y los archivos sin asignación: {models ^ set(catalog.values())}")
    for link, target in catalog.items():
        shortcut(link, target, check)
    if set(OUT.rglob("*.lnk")) != set(catalog):
        raise ValueError("Hay accesos adicionales. Revisarlos antes de actualizar el índice.")
    backups = sorted(set(files) - models)
    write_index(rows, backups, check)
    print(f"{len(catalog)} accesos resueltos, {len(backups)} copias automáticas inventariadas.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--comprobar", action="store_true", help="Verificar sin escribir")
    main(parser.parse_args().comprobar)
