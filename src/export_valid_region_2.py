import pickle
import json
from shapely.geometry import Point, MultiPoint, mapping
from pathlib import Path

# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# ✅ Load your NEW graph
GRAPH_FILE = DATA_DIR / "nav_graph_texas_main_v2.gpickle"

# ✅ Output new region file
OUT_FILE = DATA_DIR / "valid_region_texas_v2.geojson"


# ============================================================
# EXPORT REGION
# ============================================================

print("\n🚀 Exporting NEW routing region...")
print("Graph:", GRAPH_FILE)

# -----------------------------
# Load Graph
# -----------------------------
with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

print("✅ Graph loaded!")
print("Nodes:", G.number_of_nodes())

# -----------------------------
# Sample graph points
# -----------------------------
print("📌 Sampling nodes...")

sample_nodes = list(G.nodes)[::30]

points = [
    Point(G.nodes[n]["x"], G.nodes[n]["y"])
    for n in sample_nodes
]

print("Sampled points:", len(points))

# -----------------------------
# Build coverage polygon
# -----------------------------
print("🟠 Computing convex hull + buffer...")

region_poly = MultiPoint(points).convex_hull.buffer(20000)

# -----------------------------
# Write GeoJSON
# -----------------------------
geojson = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "properties": {
            "name": "Texas Routing Region V2"
        },
        "geometry": mapping(region_poly)
    }]
}

with open(OUT_FILE, "w") as f:
    json.dump(geojson, f)

print("\n✅ DONE!")
print("Saved:", OUT_FILE)
print()
