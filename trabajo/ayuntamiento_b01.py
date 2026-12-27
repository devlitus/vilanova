"""Contraste en planta del Ayuntamiento con las fincas de Centrevila."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEO = ROOT / "app/proyecto/geodatos"
ATLAS = ROOT / "atlas/datos"
sys.path.insert(0, str(GEO / "lib"))
import numpy as np
from pyproj import Transformer
import shapely as sh


def read(path):
    return json.loads(path.read_bytes())


def main():
    atlas = read(ATLAS / "atlas.json")
    inv = np.array(atlas["inv"])
    origin = np.array(atlas["origin"])
    project = Transformer.from_crs(4326, 25831, always_xy=True)

    def local(points):
        return (np.column_stack(project.transform(*points.T)) - origin) @ inv

    with (ATLAS / "direcciones.csv").open(encoding="utf-8-sig") as f:
        rows = [r for r in csv.reader(f, delimiter=";") if r[0] == "B01" and r[2] == "PZ VILA"]
    for row in rows:
        east, north, x, y = map(float, row[5:9])
        assert np.linalg.norm(([east, north] - origin) @ inv - [x, y]) < .002
    print("Portales en el atlas", [row[3] for row in rows])
    features = read(ATLAS / "edificios.geojson")["features"]
    footprints = {r["properties"]["ref"]: sh.transform(sh.geometry.shape(r["geometry"]), local)
                  for r in features if r["properties"]["zona"] == "B01"}
    assert len(footprints) == 953
    for name, obj in read(GEO / "origen.json").items():
        if not name.startswith("Ajuntament"):
            continue
        triangles = np.array(obj["faces"])[:, :, :2]
        model = sh.union_all(sh.polygons(triangles), grid_size=.001)
        print(name, round(model.area, 2))
        for ref, footprint in footprints.items():
            overlap = model.intersection(footprint).area
            if overlap > .01:
                print(ref, round(overlap, 2), round(100 * overlap / model.area, 2),
                      round(100 * overlap / footprint.area, 2))


if __name__ == "__main__":
    main()
