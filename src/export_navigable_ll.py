import json
from shapely.geometry import shape, mapping, Polygon, MultiPolygon
from pyproj import Transformer
from pathlib import Path

# ----------------------------------------------------
# Absolute Paths (never breaks)
# ----------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

INPUT  = DATA_DIR / "navigable_water_utm.geojson"
OUTPUT = DATA_DIR / "navigable_water_ll.geojson"

# ----------------------------------------------------
# CRS Transform: UTM → LonLat
# ----------------------------------------------------
to_ll = Transformer.from_crs(
    "EPSG:32616",
    "EPSG:4326",
    always_xy=True
)

# ----------------------------------------------------
# Load file
# ----------------------------------------------------
with open(INPUT) as f:
    data = json.load(f)

geom = shape(data["features"][0]["geometry"])

# ----------------------------------------------------
# Convert one ring (list of points)
# ----------------------------------------------------
def convert_ring(ring):
    return [[*to_ll.transform(x, y)] for x, y in ring]

# ----------------------------------------------------
# Convert Polygon properly (exterior + holes)
# ----------------------------------------------------
def convert_polygon(poly: Polygon):
    exterior = convert_ring(poly.exterior.coords)
    holes = [convert_ring(r.coords) for r in poly.interiors]
    return [exterior] + holes

# ----------------------------------------------------
# Convert MultiPolygon properly
# ----------------------------------------------------
coords_out = []

if isinstance(geom, Polygon):
    coords_out.append(convert_polygon(geom))

elif isinstance(geom, MultiPolygon):
    for poly in geom.geoms:
        coords_out.append(convert_polygon(poly))

else:
    raise ValueError("Unsupported geometry type: " + geom.geom_type)

# ----------------------------------------------------
# Write GeoJSON
# ----------------------------------------------------
geojson = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "properties": {},
        "geometry": {
            "type": "MultiPolygon",
            "coordinates": coords_out
        }
    }]
}

with open(OUTPUT, "w") as f:
    json.dump(geojson, f)

print("✅ Written:", OUTPUT)
print("✅ Geometry type:", geom.geom_type)
