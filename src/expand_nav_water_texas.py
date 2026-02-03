import json
from pathlib import Path
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union

# ======================================================
# PATHS
# ======================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

IN_FILE  = DATA_DIR / "navigable_water_3857.geojson"
OUT_FILE = DATA_DIR / "navigable_water_3857_expanded.geojson"

print("🌊 Loading:", IN_FILE)

with open(IN_FILE) as f:
    data = json.load(f)

geom = shape(data["features"][0]["geometry"])

# ======================================================
# ✅ EXPAND TEXAS OFFSHORE REGION (OPEN GULF)
# ======================================================

print("🟦 Adding artificial offshore Gulf water box...")

# Gulf offshore box (Texas → Louisiana shelf)
gulf_box = box(
    -9800000, 2200000,   # minx, miny
    -8700000, 3100000    # maxx, maxy
)

# Union ENC water + offshore fill
expanded = unary_union([geom, gulf_box])

# ======================================================
# SAVE
# ======================================================

out_geojson = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "properties": {"name": "expanded_nav_water"},
        "geometry": mapping(expanded)
    }]
}

with open(OUT_FILE, "w") as f:
    json.dump(out_geojson, f)

print("✅ DONE!")
print("Saved:", OUT_FILE)
