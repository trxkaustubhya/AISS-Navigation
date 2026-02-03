import json
import pickle
import networkx as nx
from shapely.geometry import MultiPoint, mapping
from pathlib import Path

# ----------------------------
# Absolute Path Setup
# ----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

GRAPH_FILE = DATA_DIR / "nav_graph.gpickle"
OUT_FILE   = DATA_DIR / "valid_region.geojson"

print("Loading graph:", GRAPH_FILE)

# ----------------------------
# Ensure graph exists
# ----------------------------
if not GRAPH_FILE.exists():
    raise FileNotFoundError(
        f"\n❌ Graph file not found:\n{GRAPH_FILE}\n\n"
        "You must run:\n"
        "python src/build_grid.py\n"
        "python src/build_graph.py\n"
    )

# ----------------------------
# Load Graph
# ----------------------------
with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

print("Computing connected components...")

components = list(nx.connected_components(G))
print("Total components:", len(components))

largest = max(components, key=len)
print("Largest component size:", len(largest))

# ----------------------------
# Create convex hull boundary
# ----------------------------
pts = [(G.nodes[n]["x"], G.nodes[n]["y"]) for n in largest]
hull = MultiPoint(pts).convex_hull

geojson = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "properties": {
            "name": "valid_routing_region"
        },
        "geometry": mapping(hull)
    }]
}

# ----------------------------
# Save Output
# ----------------------------
with open(OUT_FILE, "w") as f:
    json.dump(geojson, f)

print("✅ Written:", OUT_FILE)
