import json
from pyproj import Transformer

# UTM zone you used earlier
UTM_EPSG = "EPSG:32614"

transformer = Transformer.from_crs(
    UTM_EPSG, "EPSG:4326", always_xy=True
)

# Load route in UTM
with open("../data/route_utm.json") as f:
    route_utm = json.load(f)

# Reproject each point
route_ll = []
for x, y in route_utm:
    lon, lat = transformer.transform(x, y)
    route_ll.append([lon, lat])

# Save
with open("../data/route_latlon.json", "w") as f:
    json.dump(route_ll, f)

print("Written: data/route_latlon.json")
