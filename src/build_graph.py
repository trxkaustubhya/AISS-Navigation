import json
import pickle
from pathlib import Path
import networkx as nx
from scipy.spatial import cKDTree

# ----------------------------------------------------
# ✅ Absolute Data Directory
# ----------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

NODE_FILE  = DATA_DIR / "grid_nodes.json"
GRAPH_FILE = DATA_DIR / "nav_graph.gpickle"

print("Loading grid nodes...")
print("NODE FILE:", NODE_FILE)

if not NODE_FILE.exists():
    raise FileNotFoundError(f"❌ Missing file: {NODE_FILE}")

with open(NODE_FILE) as f:
    nodes = json.load(f)

print("Total grid nodes:", len(nodes))

coords = [(x, y) for x, y in nodes]
tree = cKDTree(coords)

G = nx.Graph()

# ----------------------------------------------------
# Add nodes
# ----------------------------------------------------
print("Adding nodes...")
for i, (x, y) in enumerate(nodes):
    G.add_node(i, x=x, y=y)

# ----------------------------------------------------
# Connect neighbors
# ----------------------------------------------------
STEP = 1000
MAX_DIST = STEP * 1.5

print("Connecting neighbors...")

for i, (x, y) in enumerate(nodes):
    dists, idxs = tree.query((x, y), k=9)

    for dist, j in zip(dists[1:], idxs[1:]):
        if dist <= MAX_DIST:
            G.add_edge(i, j, weight=dist)

print("Graph nodes:", G.number_of_nodes())
print("Graph edges:", G.number_of_edges())

# ----------------------------------------------------
# Save graph
# ----------------------------------------------------
with open(GRAPH_FILE, "wb") as f:
    pickle.dump(G, f)

print("✅ Written:", GRAPH_FILE)
