"""Registra límites y busca rodeos en la red ensayada de Centrevila."""
import csv
import heapq
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "explora/pruebas"


def read(name, *keys):
    rows = {}
    with (OUT / f"{name}-b01.csv").open(encoding="utf-8-sig", newline="") as file:
        for r in csv.DictReader(file, delimiter=";"):
            key = tuple(r[k] for k in keys) if len(keys) > 1 else r[keys[0]]
            if key in rows:
                raise ValueError(f"{name}: duplicado {key}")
            rows[key] = r
    return rows


def write(name, rows):
    with (OUT / f"{name}-b01.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


def shortest(graph, start, end):
    queue = [(0.0, start, ())]
    seen = set()
    while queue:
        length, node, path = heapq.heappop(queue)
        if node in seen:
            continue
        if node == end:
            return path
        seen.add(node)
        for other, sid, meters in graph.get(node, []):
            if other not in seen:
                heapq.heappush(queue, (length + meters, other, path + (sid,)))
    return ()


def main():
    nodes = read("nodos", "ID")
    details = read("detalle-tramos", "ID")
    profiles = read("perfiles-tramos", "Tramo")
    walks = read("marcha-tramos", "Tramo", "Prueba", "Sentido")
    axes = json.loads((OUT / "tramos-b01.json").read_text("utf-8-sig"))
    detours = {r["id"]: r["xy"] for r in json.loads(
        (OUT / "alternativas-b01.json").read_text("utf-8-sig")) if r["tipo"] == "Desvío"}
    points = {(float(r["X"]), float(r["Y"])): k for k, r in nodes.items()}
    assert len(points) == len(nodes) == 596
    assert {r["id"] for r in axes} == profiles.keys() == details.keys()
    assert len(axes) == len(profiles) == 702
    ends, lengths, incidence = {}, {}, defaultdict(list)
    graph, foot = defaultdict(list), defaultdict(list)
    restricted = set()
    for r in axes:
        sid, xy = r["id"], r["xy"]
        p, d = profiles[sid], details[sid]
        assert p["Acceso"] == d["Acceso"] == r["acceso"]
        assert p["Lote"] == d["Lote"] == r["lote"]
        assert p["OSM"] == d["OSM"] == str(r["osm"])
        a, b = ends[sid] = points[tuple(xy[0])], points[tuple(xy[-1])]
        incidence[a].append(sid)
        incidence[b].append(sid)
        if r["acceso"] == "restringido":
            restricted.add(sid)
        if p["Resultado"] not in {"Directo", "Desvío"}:
            continue
        test = "Eje" if p["Resultado"] == "Directo" else "Desvío"
        line = xy if test == "Eje" else detours[sid]
        assert (line[0], line[-1]) == (xy[0], xy[-1])
        length = sum(map(math.dist, line, line[1:]))
        for direction, goal in (("Ida", xy[-1]), ("Vuelta", xy[0])):
            w = walks[sid, test, direction]
            assert w["Origen libre"] == w["Destino libre"] == "1"
            assert w["Estado"] == "Directo" and int(w["Pasos con colisión"]) == 0
            assert abs(float(w["Caminado m"]) - length) < 1e-5
            assert math.dist(goal, [float(w["X final"]), float(w["Y final"])]) < 1e-5
        if sid in restricted or nodes[a]["Barrera"] or nodes[b]["Barrera"]:
            continue
        lengths[sid] = length
        for start, end in ((a, b), (b, a)):
            graph[start].append((end, sid, length))
            if r["acceso"] == "peatonal":
                foot[start].append((end, sid, length))

    limits = []
    assert incidence.keys() == nodes.keys() and len(restricted) == 34
    for nid, n in sorted(nodes.items()):
        ids = sorted(incidence[nid])
        assert ids == n["Tramos"].split(",") and len(ids) == int(n["Grado"])
        assert sorted({profiles[s]["Lote"] for s in ids}) == n["Lotes"].split(",")
        if n["Clase"] not in {"entre lotes", "perímetro"} and not n["Barrera"]:
            continue
        assert len(ids) == (1 if n["Clase"] == "perímetro" else 2)
        if n["Barrera"]:
            status = "contrastar paso junto al bolardo"
        elif n["Clase"] == "perímetro":
            status = "pendiente lado exterior"
        elif restricted.intersection(ids):
            status = "revisar restricción"
        elif all(s in lengths for s in ids):
            status = "enlace candidato"
        elif all(profiles[s]["Resultado"] == "Directo" for s in ids):
            status = "revisar bolardo en tramo contiguo"
        else:
            status = "pendiente continuidad"
        limits.append({**n, "Accesos": ",".join(details[s]["Acceso"] for s in ids),
                       "Resultados": ",".join(profiles[s]["Resultado"] for s in ids),
                       "Estado": status})
    assert Counter(n["Clase"] for n in limits) == {"entre lotes": 70, "perímetro": 89, "barrera": 2}

    def opposite(sid, node):
        a, b = ends[sid]
        assert node in (a, b)
        return b if a == node else a

    def route(ids, a, b):
        path = shortest(foot, a, b) or shortest(graph, a, b)
        if path:
            status = "candidata"
            for start, end, steps in ((a, b, path), (b, a, reversed(path))):
                current = start
                for sid in steps:
                    assert sid in lengths and sid not in restricted
                    current = opposite(sid, current)
                assert current == end
        elif a not in graph or b not in graph:
            status = "pendiente por extremo sin enlace"
        else:
            status = "pendiente por redes separadas"
        return {"Tramos": ",".join(ids), "Origen": a, "Destino": b,
                "Restricciones": ",".join(details[s]["access"] for s in ids),
                "Marcha": ",".join(profiles[s]["Resultado"] for s in ids),
                "Estado": status, "Ruta": ",".join(path),
                "Metros": f"{sum(lengths[s] for s in path):.3f}" if path else "",
                "Estimados": ",".join(s for s in path if details[s]["Acceso"] == "estimado"),
                "Desvíos": ",".join(s for s in path if s in detours)}

    cases = [route([s], *ends[s]) for s in sorted(restricted)]
    bollards = []
    for n in limits:
        if n["Barrera"]:
            ids = incidence[n["ID"]]
            a, b = [opposite(sid, n["ID"]) for sid in ids]
            bollards.append({"Nodo": n["ID"], **route(ids, a, b)})

    # Un rodeo de una cadena solo sirve entre los extremos exteriores de esa cadena.
    chains, remaining = [], restricted.copy()
    while remaining:
        seed = min(remaining)
        remaining.remove(seed)
        ids = [seed]
        a, b = ends[seed]
        for _ in range(2):
            while len(incidence[b]) == 2 and (available := remaining.intersection(incidence[b])):
                sid = available.pop()
                remaining.remove(sid)
                ids.append(sid)
                b = opposite(sid, b)
            ids.reverse()
            a, b = b, a
        if len(ids) > 1:
            chains.append(route(ids, a, b))

    write("limites", limits)
    write("restricciones", cases)
    write("rodeos-cadenas", chains)
    write("rodeos-bolardos", bollards)
    print("Ejes admisibles", len(lengths), "de ellos peatonales", sum(map(len, foot.values())) // 2)
    print("Límites", Counter(r["Estado"] for r in limits))
    for label, rows in (("Tramos", cases), ("Cadenas", chains), ("Bolardos", bollards)):
        print(label, len(rows), Counter(r["Estado"] for r in rows))
        for r in rows:
            if r["Ruta"]:
                print(r["Tramos"], r["Metros"], "estimados", bool(r["Estimados"]), "desvíos", bool(r["Desvíos"]))


if __name__ == "__main__":
    main()
