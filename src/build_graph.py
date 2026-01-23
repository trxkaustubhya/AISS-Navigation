import json
import math
import networkx as nx
from shapely.geometry import Point, shape
from shapely.prepared import prep
from scipy.spatial import cKDTree
import pickle

# ---------------- CONFIG ----------------
GRID_FILE = "../data/grid_nodes.json"
NAV_WATER_FILE = "../data/navigable_water_utm.geojson"
OUT_GRAPH = "../data/nav_graph.gpickle"

GRID_SPACING = 1000.0          # 🔴 ACTUAL grid spacing
NEIGHBOR_RADIUS = 2000.0       # 🔴 must be > spacing
# ---------------------------------------

print("Loading navigable water...")
with open(NAV_WATER_FILE) as f:
    nav_geom = shape(json.load(f)["features"][0]["geometry"])

nav = prep(nav_geom)

print("Loading grid nodes...")
with open(GRID_FILE) as f:
    nodes = json.load(f)

coords = [(x, y) for x, y in nodes]
print(f"Total grid nodes: {len(coords)}")

print("Building KD-tree...")
tree = cKDTree(coords)

G = nx.Graph()

print("Adding nodes...")
for i, (x, y) in enumerate(coords):
    G.add_node(i, x=x, y=y)

print("Connecting neighbors...")
edge_count = 0

for i, (x, y) in enumerate(coords):
    neighbors = tree.query_ball_point((x, y), NEIGHBOR_RADIUS)

    for j in neighbors:
        if j <= i:
            continue

        x2, y2 = coords[j]

        # midpoint safety check
        mx = (x + x2) * 0.5
        my = (y + y2) * 0.5

        if not nav.intersects(Point(mx, my)):
            continue

        dist = math.hypot(x2 - x, y2 - y)
        G.add_edge(i, j, weight=dist)
        edge_count += 1

print(f"Graph nodes: {G.number_of_nodes()}")
print(f"Graph edges: {edge_count}")

print("Saving graph...")
with open(OUT_GRAPH, "wb") as f:
    pickle.dump(G, f)

print(f"✅ Written: {OUT_GRAPH}")
