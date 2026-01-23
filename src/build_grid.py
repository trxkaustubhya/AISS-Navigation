import json
from shapely.geometry import shape, Point, box

# -------------------------
# CONFIGURATION
# -------------------------

GRID_STEP = 1000   # 1 km

# LIMIT GRID AREA (UTM meters)
# Adjust this to where you want to test (ports / corridors)
MIN_X, MIN_Y = 500_000, 2_500_000
MAX_X, MAX_Y = 900_000, 3_200_000

GRID_BBOX = box(MIN_X, MIN_Y, MAX_X, MAX_Y)

# -------------------------
# LOAD NAVIGABLE WATER
# -------------------------

with open("../data/navigable_water_utm.geojson") as f:
    data = json.load(f)

nav_geom = shape(data["features"][0]["geometry"])

# Clip navigable water to bbox
nav_geom = nav_geom.intersection(GRID_BBOX)

print("Clipped geometry type:", nav_geom.geom_type)
print("Clipped bounds:", nav_geom.bounds)

# -------------------------
# BUILD GRID
# -------------------------

nodes = []

minx, miny, maxx, maxy = nav_geom.bounds

x = minx
while x <= maxx:
    y = miny
    while y <= maxy:
        p = Point(x, y)
        if nav_geom.contains(p):
            nodes.append((x, y))
        y += GRID_STEP
    x += GRID_STEP

print("Grid nodes:", len(nodes))

# -------------------------
# SAVE
# -------------------------

with open("../data/grid_nodes.json", "w") as f:
    json.dump(nodes, f)

print("✅ Written: data/grid_nodes.json")
