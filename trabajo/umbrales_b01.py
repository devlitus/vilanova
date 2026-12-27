"""Mide los arcos de Vila y los bordes de P01–P06 sin guardar escenas."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "explora/pruebas"
GEO = ROOT / "app/proyecto/geodatos"
if "--arcos" not in sys.argv:
    sys.path.insert(0, str(GEO / "lib"))
import numpy as np


def read(path):
    return json.loads((ROOT / path).read_text("utf-8-sig"))


def profile():
    return np.loadtxt(ROOT / "explora/taller/perfil-B01.csv", delimiter=";", skiprows=1)


def blender():
    import bpy
    dg = bpy.context.evaluated_depsgraph_get()
    obj = bpy.data.objects["Porxos · w699300073"]
    v = np.array([obj.matrix_world @ p.co for p in obj.data.vertices], float)
    a = v[2, :2]
    span = v[3, :2] - a
    axis = span / np.linalg.norm(span)
    normal = np.array([-axis[1], axis[0]])
    assert 21.79 < np.linalg.norm(span) < 21.81 and normal[1] > 0

    def hit(q, direction, z=1.6):
        ok, xyz, _, _, ob, _ = bpy.context.scene.ray_cast(dg, (*q, z), direction)
        if ok:
            return [ob.name, xyz.z, float(np.linalg.norm(np.array(xyz[:2])-q))]

    def vertical(q):
        return [hit(q, (0, 0, -1)), hit(q, (0, 0, 1))]

    arches = []
    for i in range(6):
        q = a + span * ((i + .5) / 6) + normal * .275
        widths = []
        for z in (.2, 1.6):
            sides = [hit(q, (*(axis * sign), 0), z) for sign in (-1, 1)]
            assert all(p[0] == obj.name for p in sides)
            widths.append(sum(p[2] for p in sides))
        line = [q + normal * d for d in (-1, -.58, 0, .58, 1)]
        cuts = [vertical(p) for p in line]
        assert cuts[2][1][0] == obj.name
        arches.append(dict(n=i+1, xy=np.array(line).tolist(), cortes=cuts, anchos=widths))
    data = dict(version=bpy.app.version_string, arcos=arches,
                perfil=[vertical(row[1:3]) for row in profile()])
    print("B01_RAYOS=" + json.dumps(data))


JS = """
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {Streets as Centro,walk} from './app/proyecto/src/ciudad.js'
import {Streets} from './explora/src/rutas.js'
const central=new Centro(readFileSync('app/proyecto/modelos/paso.bin'))
let game
globalThis.window={pack(id,meta,s){
  const raw=gunzipSync(Buffer.from(s,'base64'))
  let k=0
  game=new Streets(meta.map(([,size])=>{
    const start=raw.byteOffset+k
    k+=(size+3)&~3
    return raw.buffer.slice(start,start+size)
  }))
}}
await import('./explora/datos/negocios.js')
await import('./explora/datos/base.js')
function test(grid,points){
  const p={...points[0]}
  if(!grid.free(p.x,p.y))return false
  for(const q of points.slice(1)){
    const dx=q.x-p.x,dy=q.y-p.y
    walk(grid,p,Math.atan2(dx,-dy),1,0,Math.hypot(dx,dy))
    if(Math.hypot(p.x-q.x,p.y-q.y)>1e-6)return false
  }
  return true
}
function rise([x,y]){
  // Apoyo de escena.js, sin el balanceo del personaje.
  const u=Math.abs((x+8.28)*.9147+(y-.83)*.4041),v=Math.abs(-(x+8.28)*.4041+(y-.83)*.9147)
  return game.height(x,y)+.026*Math.max(0,Math.min(31-u,15-v,1))
}
const result=JSON.parse(readFileSync(0,'utf8')).map((line,index)=>{
  const points=line.map(([x,y])=>({x,y}))
  const check=g=>[test(g,points),test(g,points.slice().reverse())]
  const tramo=points.filter(p=>p.y>=53&&p.y<=60)
  const lateral=index===1?{
    margen25:tramo.every(p=>[-.25,0,.25].every(dx=>[-.25,0,.25].every(dy=>central.free(p.x+dx,p.y+dy)))),
    banda:tramo.slice(1).every((p,i)=>central.clear(tramo[i],p)&&central.clear(p,tramo[i])),
    metros:points.slice(1).reduce((s,p,i)=>s+Math.hypot(p.x-points[i].x,p.y-points[i].y),0)
  }:undefined
  return {z:line.map(rise),relieve:line.map(([x,y])=>game.height(x,y)),explora:check(game),
          lateral,
          ocupado_centro:line.flatMap(([x,y],i)=>central.free(x,y)?[]:[i]),
          central:line.every(([x,y])=>Math.max(Math.abs(x),Math.abs(y))<248)?check(central):null}
})
console.log(JSON.stringify(result))
"""


def main():
    from scipy.ndimage import map_coordinates, gaussian_filter, median_filter
    from PIL import Image
    OUT.mkdir(exist_ok=True, parents=True)
    exe = os.environ.get("BLENDER_EXE", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
    cmd = [exe, "-b", "--factory-startup", "--disable-autoexec", "Vilanova - Paseo.blend",
           "--python-exit-code", "1", "--python", str(Path(__file__).resolve()), "--", "--arcos"]
    result = subprocess.check_output(cmd, cwd=ROOT).decode("utf8", errors="replace")
    data = json.loads(result.split("B01_RAYOS=")[1].splitlines()[0])
    atlas = read("atlas/datos/atlas.json")
    controls = {}

    def raster(stem, n):
        x, y, tone, h = np.array(read(stem + ".json")).T
        image = np.asarray(Image.open(ROOT / (stem + ".tif")))[:, :, 0]
        assert np.array_equal(image[y.astype(int), x.astype(int)], tone)
        fit = np.polyfit(tone[:n], h[:n], 1)
        controls[stem] = float(np.abs(np.polyval(fit, tone[n:]) - h[n:]).max())
        return np.polyval(fit, image)

    coarse = raster("app/proyecto/geodatos/terreny", 16)
    fine = raster("plazas03/datos/centre", 14)

    def sample(field, xy, west=392917, north=4564736, res=1):
        e, n = (np.array(xy) @ atlas["axes"] + atlas["origin"]).T
        return map_coordinates(field, [(north-n)/res-.5, (e-west)/res-.5], order=1, cval=np.nan)

    y, x = np.mgrid[-250:251:2, -250:251:2]
    z = sample(gaussian_filter(median_filter(coarse, 3), 3), np.c_[x.ravel(), y.ravel()])
    datum = float(z[len(z)//2])
    central = np.fromfile(ROOT/"app/proyecto/modelos/relieve.bin", "<f4")
    assert np.allclose(z-datum, central, atol=1e-6, rtol=0)
    data.update(residuos_m=controls, origen_m=datum)
    p = profile()
    alternative = p[:, 1:3].copy()
    alternative[:, 0] -= .75 * np.clip(np.minimum(p[:, 2]-53, 60-p[:, 2])/3, 0, 1)
    lines = [p[:, 1:3].tolist(), alternative.tolist()] + [r["xy"] for r in data["arcos"]]
    sections = []
    for i in range(1, 7):
        name = f"P{i:02}"
        borders = read(f"documentacion/fuentes/plazas/Revision03/datos/{name}-bordes.json")
        for j, b in enumerate(borders, 1):
            assert len(b) == 7
            lines.append([q[:2] for q in b])
            sections.append(dict(plaza=name, seccion=j, ciudad=[q[2] for q in b]))
    assert len(sections) == 695
    results = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", JS],
                        input=json.dumps(lines).encode(), cwd=ROOT))
    assert len(results) == len(lines)
    for line, item in zip(lines, results):
        high = sample(fine, line, 393120, 4564780, .5)
        low = sample(coarse, line)
        assert np.isfinite(low).all()
        item.update(xy=line, mdt1=low.tolist(), mdt05=high.tolist() if np.isfinite(high).all() else None)
    data["marcha"] = results[0]
    data["distancia"] = p[:, 0].tolist()
    data["error_perfil"] = float(np.max(np.abs(p[:, 3] - results[0]["z"])))
    data["z_anterior"] = p[:, 3].tolist()
    assert data["error_perfil"] < .00001
    data["alternativa"] = results[1]
    assert all(results[1]["central"]) and all(results[1]["explora"])
    assert results[1]["lateral"]["banda"] and results[1]["lateral"]["margen25"]
    for arch, r in zip(data["arcos"], results[2:8]):
        arch.update(r)
    for section, r in zip(sections, results[8:]):
        section.update(r)
    data["bordes"] = sections
    summary = {}
    for name in sorted({s["plaza"] for s in sections}):
        rows = [s for s in sections if s["plaza"] == name]
        diff = [abs(r["z"][4] - r["z"][2]) for r in rows if all(r["explora"])]
        err = [abs(r["z"][4] + datum - r["mdt1"][4]) for r in rows if all(r["explora"])]
        summary[name] = dict(total=len(rows), centro=sum(bool(r["central"]) and all(r["central"]) for r in rows),
                             fuera=sum(r["central"] is None for r in rows), explora=len(diff),
                             max_delta=max(diff), mediana_mdt1=float(np.median(err)), max_mdt1=max(err),
                             sin_ciudad=sum(r["ciudad"][4] is None for r in rows))
    data["resumen"] = summary
    (OUT / "umbrales-b01.json").write_text(json.dumps(data, ensure_ascii=False, allow_nan=False), "utf8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    blender() if "--arcos" in sys.argv else main()
