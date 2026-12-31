"""Contraste de cubiertas del catálogo B01 sobre la malla de edificios del ICGC."""
import csv
import sys
from collections import defaultdict
from PIL import Image
from tramos_b01 import np, out, project, read, root, sh, shape


def rows(name):
    with (root/name).open(encoding="utf-8-sig") as src:
        yield from csv.DictReader(src, delimiter=";")


def clusters(points):
    remaining = set(points)
    while remaining:
        group = [remaining.pop()]
        for x, y in group:
            for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if p in remaining:
                    remaining.remove(p)
                    group.append(p)
        yield sorted(group)


revised = '--revisado' in sys.argv
suffix = '-revisado' if revised else ''
refs = defaultdict(set)
for r in rows(f"explora/pruebas/patrimonio{suffix}-b01.csv"):
    if r["Resultado"] == "candidato":
        refs[r["Ref"]].add(int(r["Ficha A"]))
assert len(refs) == (49 if revised else 48)
parts = {f["properties"]["id"]: sh.transform(shape(f["geometry"]), project, interleaved=False)
         for f in read("atlas/datos/cuerpos.geojson")["features"] if f["properties"]["ref"] in refs and f["properties"]["plantas"] > 0}
levels = [r for r in rows("global/datos/alturas.csv")
          if r["lote"].startswith("B01-") and r["cuerpo"] in parts]
assert len({r["cuerpo"] for r in levels}) == len(levels) == len(parts) == (228 if revised else 216)
row, = [r for r in rows("global/datos/mds.csv") if r["hoja"] == "mds21"]
with Image.open(root/"global/fuentes/mds21.tif") as im:
    assert im.tag_v2[33922][3:5] == (392000,4565900) and im.tag_v2[33550][:2] == (1,1)
    grid = np.asarray(im)[:,:,0]*float(row["escala"])+float(row["offset"])-14.1

results = []
peaks = defaultdict(dict)
for r in levels:
    name = r["cuerpo"]
    ref = name.split("_")[0]
    g = parts[name]
    x,y,u,v = g.bounds
    a,b = np.meshgrid(np.arange(int(x),int(u)+1)+.5,np.arange(int(y),int(v)+1)+.5)
    valid = sh.contains_xy(g,a,b)
    a,b = a[valid],b[valid]
    assert len(a) == int(r["muestras"]), (name,len(a),r["muestras"])
    assert np.all((392000<a)&(a<394000)&(4563900<b)&(b<4565900))
    z = grid[(4565900-b).astype(int),(a-392000).astype(int)]
    if len(z):
        assert abs(np.median(z)-float(r["mediana_MDS_Z"])) < .0011, name
    top = float(r["cubierta_Z"])
    interior = sh.distance(sh.points(a,b),g.boundary) >= 1
    diff = z-top
    for px,py,h in zip(a,b,z):
        peaks[ref][px,py] = (h,name)
    results.append(dict(fichas=",".join(map(str,sorted(refs[ref]))), cuerpo=name, metodo=r["metodo"],
                        n=len(z), interiores=int(interior.sum()), altas=int((diff>=4).sum()),
                        altas_interiores=int(((diff>=4)&interior).sum()),
                        mediana_interior=round(float(np.median(diff[interior])),3) if interior.any() else ""))
assert set(peaks) == set(refs)
estimated = [r for r in results if r["metodo"].startswith("plantas")]
assert len(estimated) == (69 if revised else 67)
for group in [results,estimated]:
    print(len(group),sum(r["n"] for r in group),sum(r["altas"]>0 for r in group),
          sum(r["interiores"]==0 for r in group),sum(r["altas_interiores"]>0 for r in group))
for r in sorted(estimated,key=lambda r:-r["altas_interiores"]):
    if r["altas_interiores"]>=4:
        print(*r.values())
with (out/f"cubiertas-patrimonio{suffix}-b01.csv").open("w",encoding="utf-8-sig",newline="") as file:
    writer = csv.DictWriter(file,fieldnames=results[0],delimiter=";")
    writer.writeheader()
    writer.writerows(results)
for threshold in (3,4,5):
    count = 0
    for ref,pts in sorted(peaks.items()):
        top = max(float(r["cubierta_Z"]) for r in levels if r["cuerpo"].startswith(ref+"_"))
        for group in clusters(p for p,(z,_) in pts.items() if z-top >= threshold):
            if len(group)>=4:
                count += 1
                print(threshold, sorted(refs[ref]),len(group),sorted({pts[p][1] for p in group}),
                      round(max(pts[p][0] for p in group)-top,3),tuple(map(float,group[0])))
    print("Grupos",threshold,count)

if revised:
    assert refs["3249519CF9634N"] == {19} and refs["3348101CF9634N"] == {74}
    pts = peaks["3249519CF9634N"]
    top = max(float(r["cubierta_Z"]) for r in levels if r["cuerpo"].startswith("3249519CF9634N_"))
    group = max(clusters(p for p,(z,_) in pts.items() if z-top>=4),key=len)
    assert len(group)==26 and sum(pts[p][1].endswith("_part1") for p in group)==19
    print("A-19", np.min(group,axis=0), np.max(group,axis=0), np.mean(group,axis=0))
