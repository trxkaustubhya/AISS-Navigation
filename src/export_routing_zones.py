import pickle
import json
import networkx as nx
from pathlib import Path
from shapely.geometry import Point, mapping
from pyproj import Transformer

# -----------------------------
# PATHS
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

GRAPH_FILE = DATA_DIR / "nav_graph.gpickle"
OUT_FILE   = DATA_DIR / "routing_zones.geojson"

print("Loading graph:", GRAPH_FILE)

with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

# -----------------------------
# CONNECTED COMPONENTS
# -----------------------------
print("Computing connected components...")
components = sorted(nx.connected_components(G), key=len, reverse=True)

print("Total components:", len(components))
print("Top 3 sizes:", [len(c) for c in components[:3]])

# -----------------------------
# CRS Conversion
# Graph is EPSG:3857 → Leaflet needs lon/lat
# -----------------------------
to_ll = Transformer.from_crs("EPSG:3857", "EPSG:4326", always_xy=True)

# -----------------------------
# EXPORT TOP 3 COMPONENTS
# -----------------------------
colors = ["purple", "orange", "yellow"]
features = []

for idx, comp in enumerate(components[:3]):

    sampled_nodes = list(comp)[::50]  # sample every 50th node

    coords = []
    for node in sampled_nodes:
        x = G.nodes[node]["x"]
        y = G.nodes[node]["y"]

        lon, lat = to_ll.transform(x, y)
        coords.append([lon, lat])

    features.append({
        "type": "Feature",
        "properties": {
            "zone": idx + 1,
            "color": colors[idx],
            "size": len(comp)
        },
        "geometry": {
            "type": "MultiPoint",
            "coordinates": coords
        }
    })

geojson = {
    "type": "FeatureCollection",
    "features": features
}

with open(OUT_FILE, "w") as f:
    json.dump(geojson, f)

print("✅ Written:", OUT_FILE)
