import json
from pathlib import Path
from shapely.geometry import shape, mapping
from pyproj import Transformer

# ----------------------------------------------------
# ✅ Always use absolute paths
# ----------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

INPUT_FILE = DATA_DIR / "navigable_water_ll.geojson"
OUTPUT_FILE = DATA_DIR / "navigable_water_3857.geojson"

print("Loading navigable water (LL)...")
print("INPUT:", INPUT_FILE)

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"❌ Missing file: {INPUT_FILE}")

# ----------------------------------------------------
# Transformer: EPSG:4326 → EPSG:3857
# ----------------------------------------------------
to_3857 = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:3857",
    always_xy=True
)

# ----------------------------------------------------
# Load GeoJSON
# ----------------------------------------------------
with open(INPUT_FILE) as f:
    data = json.load(f)

geom = shape(data["features"][0]["geometry"])

# ----------------------------------------------------
# Reproject geometry
# ----------------------------------------------------
def reproject_coords(coords):
    return [to_3857.transform(lon, lat) for lon, lat in coords]

new_polys = []

if geom.geom_type == "Polygon":
    exterior = reproject_coords(geom.exterior.coords)
    new_polys = [[exterior]]

elif geom.geom_type == "MultiPolygon":
    for poly in geom.geoms:
        exterior = reproject_coords(poly.exterior.coords)
        new_polys.append([exterior])

else:
    raise ValueError("Unsupported geometry type:", geom.geom_type)

# ----------------------------------------------------
# Save Output
# ----------------------------------------------------
out_geojson = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "geometry": {
            "type": "MultiPolygon",
            "coordinates": new_polys
        }
    }]
}

with open(OUTPUT_FILE, "w") as f:
    json.dump(out_geojson, f)

print("✅ Written:", OUTPUT_FILE)
