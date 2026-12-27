"""Coteja cubiertas y vuelos de dos candidatos de B01 en Explora y Blender."""
import base64
import csv
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if "--medir" not in sys.argv:
    sys.path.insert(0, str(ROOT / "app/proyecto/geodatos/lib"))
import numpy as np

def read(name):
    return json.loads((ROOT / name).read_bytes())


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src, delimiter=";"))


def references():
    catalog = rows("explora/pruebas/patrimonio-b01.csv")
    result = {}
    for code in ("23", "72"):
        matches = {r["Ref"].strip() for r in catalog if r["Ficha A"] == code
                   and r["Resultado"] == "candidato" and r["Ref"].strip()}
        if len(matches) != 1:
            raise ValueError(f"A-{code} tiene {len(matches)} referencias candidatas en B01")
        result["A-" + code] = matches.pop()
    if result["A-23"] == result["A-72"]:
        raise ValueError("A-23 y A-72 tienen la misma referencia")
    return result


BY_CODE = references()
REFS = set(BY_CODE.values())


def heights():
    return [r for r in rows("global/datos/alturas.csv") if r["cuerpo"].split("_")[0] in REFS]


def package(name):
    text = (ROOT / "explora/datos" / (name + ".js")).read_text("utf8")
    key, entries, raw = json.loads("[" + text[12:-1] + "]")
    assert key == name
    buf = gzip.decompress(base64.b64decode(raw))
    k = 0
    for label, n, m, color in entries:
        assert color == 1
        v = np.frombuffer(buf, "<f4", n*3, k).reshape(-1, 3)
        k += 12*n
        f = np.frombuffer(buf, "<u4", m*3, k).reshape(-1, 3)
        k += 12*m + (3*m+3)//4*4
        yield label, v[:, [0, 2, 1]] * [1, -1, 1], f
    assert k == len(buf)


def blender():
    import bpy
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / "explora/taller"))
    from malla import mesh
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/"global/zonas/B01.blend"), load_ui=False)
    result = dict(version=bpy.app.version_string, cubiertas={}, tipos={})
    for r in heights():
        o = next(o for o in bpy.context.scene.objects if o.get("Lote") == r["lote"])
        faces = o.data.attributes["cuerpo"].data
        polys = [p for p in o.data.polygons if faces[p.index].value == int(r["indice"])
                 and p.material_index in (2, 3)]
        assert polys
        result["cubiertas"][r["cuerpo"]] = [
            [list(o.matrix_world @ o.data.vertices[i].co) for i in p.vertices] for p in polys]
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/"fachadas/Centrevila.blend"), load_ui=False)
    modules = {name: (v, f) for name, v, f in package("tipos")}
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        key = o.name[:3] + "-" + o["pieza"][0]
        v, f, _ = mesh(o)
        v -= np.array(o.location)
        verts, triangles = modules[key]
        assert np.array_equal(f, triangles) and np.allclose(v, verts, atol=.00001, rtol=0), key
        # La matriz de barrio.js coloca la pieza 7,7 cm fuera de la línea
        # de anclaje y escala su profundidad al 83 %.
        depths = {}
        for p in o.data.polygons:
            mat = o.data.materials[p.material_index].name
            d = max(.077 - .83 * float(verts[i, 1]) for i in p.vertices)
            depths[mat] = max(depths.get(mat, -float("inf")), d)
        result["tipos"][key] = dict(triangulos=len(f), fondo=depths)
    assert len(result["tipos"]) == 25
    print("B01_RESULT=" + json.dumps(result))


def main():
    import shapely as sh
    from pyproj import Transformer
    exe = os.environ.get("BLENDER_EXE", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
    cmd = [exe, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1",
           "--python", str(Path(__file__).resolve()), "--", "--medir"]
    output = subprocess.check_output(cmd, cwd=ROOT).decode("utf8", errors="replace")
    model = json.loads(output.split("B01_RESULT=")[1].splitlines()[0])
    atlas = read("atlas/datos/atlas.json")
    project = Transformer.from_crs(4326, 25831, always_xy=True).transform

    def local(q):
        return (np.array(project(*q.T)).T - atlas["origin"]) @ atlas["inv"]

    bodies = {f["properties"]["id"]: sh.transform(sh.geometry.shape(f["geometry"]), local)
              for f in read("atlas/datos/cuerpos.geojson")["features"] if f["properties"]["ref"] in REFS}
    assert len(bodies) == len(heights()) == 8
    front = [f for f in read("explora/datos/frentes.json") if f["ref"] in REFS]
    shops = (ROOT / "explora/datos/negocios.js").read_text("utf8")
    assert not any(ref in shops for ref in REFS)
    roads = [(name, sh.LineString(q)) for name, q in read("explora/datos/ejes.json") if name]
    for f in front:
        point = sh.Point(f["x"], f["y"])
        f["via_proxima"] = min(roads, key=lambda pair: pair[1].distance(point))[0]
        f["cuerpo"] = min((key for key in bodies if key.startswith(f["ref"])),
                          key=lambda key: bodies[key].distance(point))
        f["principal"] = f'F0{f["kind"]}-1'
        print(f["ref"], f["via_proxima"], f["cuerpo"], f["principal"], f["w"])
    # Los lotes de Explora agrupan cuerpos sin referencia. Asignar por
    # intersección del techo horizontal completo y comprobar la superficie.
    roofs = []
    for _, v, faces in package("barrio"):
        t = v[faces]
        roofs.extend(t[(np.ptp(t[:, :, 2], axis=1) < .00001) &
                       (t[:, :, 0].mean(1) > -35) & (t[:, :, 0].mean(1) < 52) &
                       (t[:, :, 1].mean(1) > 205) & (t[:, :, 1].mean(1) < 325)])
    roofs = np.array(roofs)
    pts = sh.points(roofs[:, :, :2].mean(1))
    summary = []
    for row in heights():
        key = row["cuerpo"]
        g = bodies[key]
        masks = {}
        for version, triangles in (("blender", np.array(model["cubiertas"][key])),
                                   ("explora", roofs[sh.contains(g, pts)])):
            assert len(triangles) and np.ptp(triangles[:, :, 2]) < .0001
            surface = sh.union_all(sh.polygons(triangles[:, :, :2]), grid_size=.0001)
            diff = g.symmetric_difference(surface).area
            assert diff < .01, (key, version, diff)
            masks[version] = dict(z=float(triangles[0, 0, 2]), error_m2=diff,
                                  triangulos=len(triangles))
        assert abs(float(row["cubierta_Z"]) - masks["blender"]["z"]) < .001
        info = dict(**row, **masks, area=g.area, centro=list(g.centroid.coords[0]))
        summary.append(info)
        print(key, round(g.area, 3), round(masks["blender"]["z"], 3), round(masks["explora"]["z"], 3))
    padua = next(f for f in front if f["ref"] == BY_CODE["A-72"])
    assert padua["principal"] == "F03-1" and padua["n"] == 3
    line = sh.LineString([[padua["x"] - s*padua["dy"]*padua["w"]/2,
                           padua["y"] + s*padua["dx"]*padua["w"]/2] for s in (-1, 1)])
    gap = line.distance(bodies[BY_CODE["A-72"] + "_part5"])
    print("Distancia al cuerpo 5 de Bolet", gap)
    sant = next(f for f in front if f["ref"] == BY_CODE["A-23"] and f["via_proxima"] == "Carrer de Sant Antoni")
    north = sh.LineString([[sant["x"] - s*sant["dy"]*sant["w"]/2,
                            sant["y"] + s*sant["dx"]*sant["w"]/2] for s in (-1, 1)])
    setback = north.distance(bodies[BY_CODE["A-23"] + "_part3"])
    print("Distancia del cuerpo 3 a Sant Antoni", setback)
    assert len(front) == 6 and setback > 7 and gap > 4
    assert model["tipos"]["F03-1"]["fondo"]["cristal"] < .19
    assert model["tipos"]["F01-1"]["fondo"]["cristal"] > .72
    for key in ("F03-1", "F03-2", "F01-1"):
        depths = model["tipos"][key]["fondo"]
        print(key, {k: round(v, 4) for k, v in depths.items()})
    data = dict(version=model["version"], cuerpos=summary, frentes=front, tipos=model["tipos"],
                distancia_cuerpo_5_padua=gap, distancia_cuerpo_3_sant_antoni=setback)
    out = ROOT / "explora/pruebas/singulares-b01.json"
    out.parent.mkdir(exist_ok=True, parents=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), "utf8")


if __name__ == "__main__":
    blender() if "--medir" in sys.argv else main()
