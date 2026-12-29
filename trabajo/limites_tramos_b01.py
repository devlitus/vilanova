"""Contrasta límites del atlas y del recorte de lotes, sin alterar los originales."""
import math
from tramos_b01 import metric, np, read, sh, shape

atlas = read("atlas/datos/atlas.json")
origin, inv = np.array(atlas["origin"]), np.array(atlas["inv"])
parts = [metric(shape(f["geometry"])) for f in read("atlas/datos/lotes.geojson")["features"]
         if f["properties"]["zona"] == "B01"]
assert len(parts) == 13
lots = sh.transform(sh.union_all(parts), lambda p: (p - origin) @ inv)
ring = sh.Polygon(read("explora/datos/perimetro-b01.json"))
assert ring.is_valid and lots.is_valid
assert np.allclose(ring.exterior.coords, (np.array(atlas["zones"]["B01"]["rings"][0]) - origin) @ inv,
                   rtol=0, atol=1e-8)
print("Hausdorff entre límites (mm)", 1000 * lots.boundary.hausdorff_distance(ring.boundary))
axes = {r["id"]: r for r in read("explora/pruebas/tramos-b01.json")}
alts = {r["id"]: r for r in read("explora/pruebas/alternativas-b01.json")}
assert len(axes) == 702 and len(alts) == 25
for name, data in [("Ejes", axes), ("Alternativas", alts)]:
    lines = [sh.LineString(r["xy"]) for r in data.values()]
    for label, polygon in [("atlas", ring), ("lotes", lots)]:
        outside = [a.difference(polygon).length for a in lines]
        ends = [sh.Point(a.coords[i]).distance(polygon) for a in lines for i in [0, -1]]
        envelope = polygon.buffer(.001)
        assert all(envelope.covers(a) for a in lines)
        print(name, label, "líneas con longitud fuera", sum(d > 0 for d in outside),
              "máx exterior mm", max(outside)*1000, "extremos fuera", sum(d > 0 for d in ends),
              "máx distancia mm", max(ends)*1000)

key = "B01-T2110-804685549-01"
xy = alts[key]["xy"]
assert xy[0] == axes[key]["xy"][0] and xy[-1] == axes[key]["xy"][-1]
original = sh.LineString(xy)
start = original.interpolate(.01)
inside = sh.LineString([start.coords[0], *xy[1:]])
assert math.isclose(original.length - inside.length, .01, abs_tol=1e-9)
for label, polygon in [("atlas", ring), ("lotes", lots)]:
    print("Santa Eulàlia", label, "exterior mm", original.difference(polygon).length*1000,
          "distancia extremo mm", sh.Point(xy[0]).distance(polygon)*1000,
          "margen variante mm", inside.distance(polygon.boundary)*1000)
    assert polygon.covers(inside)
restricted = [sh.LineString(r["xy"]) for r in axes.values() if r["acceso"] == "restringido"]
assert len(restricted) == 34 and all(inside.disjoint(a) for a in restricted)
