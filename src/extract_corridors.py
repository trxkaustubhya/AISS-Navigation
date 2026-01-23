from osgeo import ogr
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
import json
from pathlib import Path

# -----------------------
# Paths
# -----------------------
def open_all_encs(enc_root):
    enc_datasets = []
    for path in Path(enc_root).rglob("*.000"):
        print(f"Loading ENC: {path}")
        ds = ogr.Open(str(path))
        if ds:
            enc_datasets.append(ds)
    if not enc_datasets:
        raise RuntimeError("No ENC .000 files found")
    return enc_datasets

OUT_PATH = "../data/corridors.geojson"

# -----------------------
# Open ENC
# -----------------------
ogr.UseExceptions()
enc_datasets = open_all_encs("../data/enc")


corridor_geoms = []

# -----------------------
# Extract corridor layers
# -----------------------
for ds in enc_datasets:
    for i in range(ds.GetLayerCount()):
        layer = ds.GetLayerByIndex(i)
        layer.ResetReading()
        lname = layer.GetName()

        if lname not in ("FAIRWY", "DRGARE"):
            continue

        print(f"Extracting {lname} ({layer.GetFeatureCount()} features)")

        for feat in layer:
            geom = feat.GetGeometryRef()
            if geom is None:
                continue

            shp = shape(json.loads(geom.ExportToJson()))
            if not shp.is_empty:
                corridor_geoms.append(shp)

# -----------------------
# Merge corridors
# -----------------------
if not corridor_geoms:
    raise RuntimeError("No corridor geometries found in ENC")

corridors = unary_union(corridor_geoms)

# -----------------------
# Export GeoJSON
# -----------------------
geojson = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "properties": {
            "source": "ENC",
            "layers": ["FAIRWY", "DRGARE"]
        },
        "geometry": mapping(corridors)
    }]
}

Path(OUT_PATH).parent.mkdir(parents=True, exist_ok=True)
with open(OUT_PATH, "w") as f:
    json.dump(geojson, f)

print("✅ Written:", OUT_PATH)
print("Geometry type:", corridors.geom_type)
