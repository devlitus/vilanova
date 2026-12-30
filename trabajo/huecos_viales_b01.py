"""Revisa únicamente los huecos de los ensayos T1911 y T2008 de norte_b01.mjs."""
import xml.etree.ElementTree as ET

from tramos_b01 import metric, np, read, root, sh
from shapely.ops import substring

atlas = read("atlas/datos/atlas.json")
origin, inv = np.array(atlas["origin"]), np.array(atlas["inv"])


def local(polygon):
    area = sh.transform(metric(polygon), lambda points: (points - origin) @ inv)
    assert area.is_valid
    return area


def vila():
    doc = ET.parse(root / "app/proyecto/geodatos/centro.osm")
    nodes = {n.get("id"): (float(n.get("lon")), float(n.get("lat"))) for n in doc.findall("node")}
    relation = doc.find("relation[@id='8487914']")
    tags = {t.get("k"): t.get("v") for t in relation.findall("tag")}
    assert tags["highway"] == "pedestrian" and tags["area"] == "yes"
    rings = {}
    for member in relation.findall("member"):
        way = doc.find(f"way[@id='{member.get('ref')}']")
        assert member.get("role") not in rings
        rings[member.get("role")] = [nodes[n.get("ref")] for n in way.findall("nd")]
    return local(sh.Polygon(rings["outer"], [rings["inner"]]))


def pedestrian(way):
    assert way["tags"]["highway"] == "pedestrian" and way["tags"]["area"] == "yes"
    return local(sh.Polygon([(n["lon"], n["lat"]) for n in way["geometry"]]))


def corridors(segments, roads, category):
    # Mismo ancho por eje y misma discretización de curvas que barrio.py.
    # Se usan los tramos recortados de B01. Se excluyen todos los restringidos.
    bands = []
    for segment in segments:
        road = roads[segment["osm"]]
        if segment["acceso"] != category or road["tipo"] == "túnel":
            continue
        width = road["ancho"]
        if ways[segment["osm"]]["tags"]["highway"] == "pedestrian":
            width = max(width, 5.5)
        bands.append(sh.LineString(segment["xy"]).buffer(width / 2, quad_segs=3))
    return sh.union_all(bands)


def inspect(route, direction):
    path = sh.LineString(route["xy"] if direction == "ida" else route["xy"][::-1])
    result = route[direction]
    assert abs(path.length - result["metros"]) < 1e-6
    assert result["exterior"] == result["choques"] == 0
    assert district.covers(path)
    assert path.distance(restricted) >= route["exclusion"]
    # Los huecos agrupan pasos según su punto final. Mantener todos los giros.
    gaps = [substring(path, h["inicio"], h["fin"]) for h in result["huecos"]]
    assert abs(sum(g.length for g in gaps) - result["fuera"]) < 1e-6
    common = [g for g in gaps if square.covers(g)]
    assert len(common) == 1
    rest = [g for g in gaps if not square.covers(g)]
    print(route["id"], direction, f"Vila {common[0].length:.3f} m")
    if route["id"] == "B01-T1911":
        assert len(rest) == 2 and all(sant_antoni.covers(g) for g in rest)
        print("  Sant Antoni", [round(g.length, 3) for g in rest])
        return
    assert len(rest) == 1
    south = rest[0]
    # Comprobar la fila de la máscara central en cada fin de paso de 5 cm.
    steps = round(south.length / 0.05)
    assert abs(south.length - 0.05 * steps) < 1e-6
    points = sh.line_interpolate_point(south, np.arange(1, steps + 1) * 0.05)
    rows = 1000 + np.floor(4 * sh.get_y(points) + 0.5)
    assert (rows < 0).all()
    outside_area = south.difference(rambla)
    outside_foot = outside_area.difference(foot)
    unmatched = outside_foot.difference(estimated)
    parts = [g for g in sh.get_parts(unmatched) if g.length > 1e-8]
    print(f"  Sur {south.length:.3f} m en {steps} pasos fuera de la rejilla central")
    print(f"  Área {south.length - outside_area.length:.3f} m, "
          f"bandas peatonales {outside_area.length - outside_foot.length:.3f} m, "
          f"estimadas {outside_foot.length - unmatched.length:.3f} m")
    print(f"  Sin cobertura {unmatched.length:.3f} m en {len(parts)} intervalos, "
          f"máximo {max(g.length for g in parts):.3f} m")
    for g in parts:
        print(f"    {path.project(sh.Point(g.coords[0])):.3f}–"
              f"{path.project(sh.Point(g.coords[-1])):.3f} m desde el inicio del sentido")


if __name__ == "__main__":
    ways = {w["id"]: w for w in read("global/fuentes/ejes.json")["elements"] if w["type"] == "way"}
    roads = {f["properties"]["osm"]: f["properties"] for f in read("global/datos/red.geojson")["features"]}
    district = sh.Polygon(read("explora/datos/perimetro-b01.json"))
    segments = read("explora/pruebas/tramos-b01.json")
    restricted = sh.union_all([sh.LineString(s["xy"]) for s in segments if s["acceso"] == "restringido"])
    foot = corridors(segments, roads, "peatonal")
    estimated = corridors(segments, roads, "estimado")
    square, sant_antoni, rambla = vila(), pedestrian(ways[161462401]), pedestrian(ways[680786862])
    routes = {r["id"]: r for r in read("explora/pruebas/pavimento-b01.json")}
    for lot in ("B01-T1911", "B01-T2008"):
        for direction in ("ida", "vuelta"):
            inspect(routes[lot], direction)
