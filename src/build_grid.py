import json
from pathlib import Path
from shapely.geometry import shape, Point, box
from shapely.prepared import prep

# ----------------------------------------------------
# ✅ Absolute Data Directory
# ----------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

NAV_FILE  = DATA_DIR / "navigable_water_3857.geojson"
OUT_FILE  = DATA_DIR / "grid_nodes.json"

GRID_STEP = 600


# Florida + Gulf bounding box (EPSG:3857)
MIN_X, MIN_Y = -9200000, 2800000
MAX_X, MAX_Y = -8200000, 4200000

GRID_BBOX = box(MIN_X, MIN_Y, MAX_X, MAX_Y)

print("Loading navigable water...")
print("NAV FILE:", NAV_FILE)

if not NAV_FILE.exists():
    raise FileNotFoundError(f"❌ Missing file: {NAV_FILE}")

# ----------------------------------------------------
# Load polygon
# ----------------------------------------------------
with open(NAV_FILE) as f:
    data = json.load(f)

nav_geom = shape(data["features"][0]["geometry"])
nav_geom = nav_geom.intersection(GRID_BBOX)

print("Clipped bounds:", nav_geom.bounds)

# Prepare geometry (fast contains)
nav_geom = prep(nav_geom)

# ----------------------------------------------------
# Build grid nodes
# ----------------------------------------------------
nodes = []
minx, miny, maxx, maxy = GRID_BBOX.bounds

x = minx
count = 0

print("Building grid...")

while x <= maxx:
    y = miny
    while y <= maxy:
        if nav_geom.contains(Point(x, y)):
            nodes.append([x, y])
            count += 1
        y += GRID_STEP
    x += GRID_STEP

print("Grid nodes:", count)

# ----------------------------------------------------
# Save nodes
# ----------------------------------------------------
with open(OUT_FILE, "w") as f:
    json.dump(nodes, f)

print("✅ Written:", OUT_FILE)
