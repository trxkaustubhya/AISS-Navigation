from shapely.geometry import shape, Point
import json

with open("data/navigable_water_3857.geojson") as f:
    data = json.load(f)

water = shape(data["features"][0]["geometry"])

# Galveston point
p = Point(-9480000, 3450000)

print("Texas water exists?", water.contains(p))
