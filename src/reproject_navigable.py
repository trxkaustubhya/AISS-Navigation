import json
from shapely.geometry import shape, mapping
from shapely.ops import transform
from pyproj import Transformer

# Load SAFE water (before land subtraction)
with open("../data/safe_water.geojson") as f:
    data = json.load(f)


geom = shape(data["features"][0]["geometry"])

# ---- USE BOUNDS INSTEAD OF CENTROID ----
minx, miny, maxx, maxy = geom.bounds
lon = (minx + maxx) / 2
lat = (miny + maxy) / 2

# Determine UTM zone
utm_zone = int((lon + 180) / 6) + 1

# Handle hemisphere
if lat >= 0:
    epsg_utm = 32600 + utm_zone   # Northern hemisphere
else:
    epsg_utm = 32700 + utm_zone   # Southern hemisphere

print("Using UTM EPSG:", epsg_utm)

transformer = Transformer.from_crs(
    "EPSG:4326", f"EPSG:{epsg_utm}", always_xy=True
)

project = lambda x, y: transformer.transform(x, y)

geom_utm = transform(project, geom)

# Save projected geometry
out = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "properties": {
            "crs": f"EPSG:{epsg_utm}"
        },
        "geometry": mapping(geom_utm)
    }]
}

with open("../data/navigable_water_utm.geojson", "w") as f:
    json.dump(out, f)

print("Written: data/navigable_water_utm.geojson")
print("Bounds (meters):", geom_utm.bounds)
