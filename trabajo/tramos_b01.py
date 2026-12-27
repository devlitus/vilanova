"""Divide los ejes de Centrevila con la topología de OSM y los límites del atlas."""
import csv
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "app/proyecto/geodatos/lib"))
import numpy as np
import shapely as sh
from pyproj import Transformer
from shapely.geometry import shape

out = root / "explora/pruebas"
project = Transformer.from_crs(4326, 25831, always_xy=True).transform


def read(path):
    return json.loads((root / path).read_text("utf-8-sig"))


def metric(geometry):
    return sh.transform(geometry, project, interleaved=False)


def access(t):
    # Las etiquetas para automóviles no determinan el permiso de ir a pie.
    rule = t.get("foot", t.get("access"))
    if rule in {"no", "private", "customers", "psv", "destination", "delivery"}:
        return "restringido"
    if t.get("foot") in {"yes", "designated", "permissive"}:
        return "peatonal"
    if t["highway"] in {"footway", "pedestrian", "steps"}:
        return "peatonal"
    return "estimado"


def table(name, header, rows):
    with (out / (name + "-b01.csv")).open("w", encoding="utf-8-sig", newline="") as file:
        w = csv.writer(file, delimiter=";")
        w.writerow(header.split())
        w.writerows(sorted(rows))


def main():
    atlas = read("atlas/datos/atlas.json")
    origin, inv = np.array(atlas["origin"]), np.array(atlas["inv"])

    def local(q):
        return ((np.asarray(q) - origin) @ inv).round(6).tolist()

    lots = {f["properties"]["id"]: metric(shape(f["geometry"]))
            for f in read("atlas/datos/lotes.geojson")["features"] if f["properties"]["zona"] == "B01"}
    zone = sh.union_all(list(lots.values()))
    assert len(lots) == 13 and abs(sum(g.area for g in lots.values()) - zone.area) < 1e-6
    with (root / "explora/taller/calles-B01.csv").open(encoding="utf-8-sig") as file:
        game = {int(r["OSM"]): r["Tipo"] for r in csv.DictReader(file, delimiter=";")}
    game_axes = {k for k, kind in game.items() if kind != "área peatonal"}
    ways = {w["id"]: w for w in read("global/fuentes/ejes.json")["elements"] if w["type"] == "way"}
    roads = {f["properties"]["osm"]: f for f in read("global/datos/red.geojson")["features"]}
    axes = {}
    sh.prepare(zone)
    for k, f in roads.items():
        g = metric(shape(f["geometry"]))
        if k not in game_axes and not zone.intersects(g):
            continue
        w = ways[k]
        assert "highway" in w["tags"] and len(w["nodes"]) == len(g.coords)
        p = metric(sh.LineString([(a["lon"], a["lat"]) for a in w["geometry"]]))
        assert g.equals_exact(p, 1e-6) and p.is_simple
        axes[k] = p
    assert game_axes <= axes.keys()

    xml = ET.parse(root / "app/proyecto/geodatos/centro.osm")
    barriers = {int(n.get("id")): tag.get("v") for n in xml.findall("node")
                if (tag := n.find("tag[@k='barrier']")) is not None}
    members, areas = defaultdict(set), defaultdict(set)
    for k in axes:
        for n in ways[k]["nodes"]:
            members[n].add(k)
    for k, w in ways.items():
        if w["tags"].get("area") == "yes" and w["tags"].get("highway") == "pedestrian":
            for n in w["nodes"]:
                if n in members:
                    areas[n].add(k)

    segments, details = [], []
    endpoints = defaultdict(list)
    nodes = {}
    counts = Counter()
    lengths = Counter()
    for k, g in sorted(axes.items()):
        w = ways[k]
        t = w["tags"]
        refs = w["nodes"]
        cuts = [0]
        for i, n in enumerate(refs):
            nodes[g.coords[i]] = n
            if 0 < i < len(refs)-1 and (len(members[n]) > 1 or areas[n] or n in barriers):
                cuts.append(i)
        cuts.append(len(refs)-1)
        for a, b in zip(cuts, cuts[1:]):
            line = sh.LineString(g.coords[a:b+1])
            for lot, boundary in lots.items():
                for part in sh.get_parts(line.intersection(boundary)):
                    if part.geom_type != "LineString" or part.length == 0:
                        continue
                    counts[lot, k] += 1
                    lengths[lot, k] += part.length
                    sid = f"{lot}-{k}-{counts[lot,k]:02}"
                    xy = local(part.coords)
                    assert sh.LineString(xy).length > 0
                    segments.append(dict(id=sid, lote=lot, osm=k, acceso=access(t), xy=xy))
                    for pt in (part.coords[0], part.coords[-1]):
                        endpoints[tuple(local(pt))].append((sid, lot, k, pt))
                    details.append([sid, lot, k, "juego" if k in game_axes else "adicional",
                                    t["highway"], t.get("foot", ""), t.get("access", ""), access(t),
                                    round(part.length, 6), t.get("name", "")])
        assert abs(sum(lengths[lot, k] for lot in lots) - zone.intersection(g).length) < 1e-6, k
    segments.sort(key=lambda s: s["id"])
    assert len({s["id"] for s in segments}) == len(segments)
    joints, summary, relations = [], Counter(), []
    for (x, y), items in sorted(endpoints.items()):
        p = items[0][3]
        assert all(q == p for _, _, _, q in items)
        n = nodes.get(p)
        owners = sorted({lot for _, lot, _, _ in items})
        if zone.boundary.distance(sh.Point(p)) < 1e-6:
            kind = "perímetro"
        elif len(owners) > 1:
            kind = "entre lotes"
        elif len(items) >= 3:
            kind = "cruce"
        elif len(members[n]) > 1:
            kind = "enlace"
        elif n in barriers:
            kind = "barrera"
        elif areas[n]:
            kind = "área"
        elif len(items) == 2:
            kind = "cierre de anillo"
        else:
            kind = "extremo"
        jid = f"N{n}" if n else f"L{x:.6f},{y:.6f}"
        joints.append([jid, kind, ",".join(owners), x, y, len(items), barriers.get(n, ""),
                       ",".join(map(str, sorted(areas[n]))), ",".join(sorted(s for s, *_ in items))])
        for owner in owners:
            summary[owner, kind] += 1
    assert len({r[0] for r in joints}) == len(joints)
    assert sum(r[5] for r in joints) == 2 * len(segments)
    with (out / "red-lotes-B01.csv").open(encoding="utf-8-sig") as file:
        for row in csv.DictReader(file, delimiter=";"):
            lot, k = row["Lote"], int(row["OSM"])
            if row["Intersección"] == "eje":
                assert abs(float(row["Medida"]) - lengths[lot, k]) < 0.000501
            else:
                assert not counts[lot, k]
                relations.append([lot, k, row["Intersección"], row["Medida"], row["Unidad"]])
    assert len(relations) + sum(k in game_axes for lot, k in counts) == 462
    extra = []
    for k, w in ways.items():
        if k in game or k in roads or len(w.get("geometry", [])) < 2:
            continue
        pts = [(a["lon"], a["lat"]) for a in w["geometry"]]
        area = w["tags"].get("area") == "yes" and pts[0] == pts[-1]
        g = metric(sh.Polygon(pts).buffer(0) if area else sh.LineString(pts))
        if not zone.intersects(g):
            continue
        for lot, geom in lots.items():
            part = g.intersection(geom)
            value = part.area if area else part.length
            if value:
                extra.append([lot, k, w["tags"]["highway"], round(value, 6), "m²" if area else "m"])
    table("nodos", "ID Clase Lotes X Y Grado Barrera AreasOSM Tramos", joints)
    table("contactos", "Lote OSM Clase Medida Unidad", relations)
    table("contraste", "Lote OSM Tipo Medida Unidad", extra)
    print("Nodos", len(joints), Counter(r[1] for r in joints))
    print("Contraste", Counter(t for k, t in {(r[1], r[2]) for r in extra}))
    print("Barreras", [(j[0], j[2], j[6]) for j in joints if j[6]])
    print("Acceso", Counter(r[6] for r in details if r[7] == "restringido"))
    for lot in sorted(lots):
        codes = ("peatonal", "estimado", "restringido")
        print("|", lot, "|", " | ".join(str(sum(r[1] == lot and r[7] == c for r in details))
              for c in codes), "|", summary[lot,"cruce"], "|", summary[lot,"entre lotes"], "|",
              summary[lot,"perímetro"], "|")
    (out / "tramos-b01.json").write_text(json.dumps(segments, separators=(",", ":")) + "\n", "utf8")
    table("detalle-tramos", "ID Lote OSM Origen Tipo foot access Acceso Metros Nombre", details)
    print(len(segments), Counter(s["acceso"] for s in segments), sum(lengths.values()))
    print("Adicionales", sorted(axes.keys() - game_axes))


if __name__ == "__main__":
    main()
