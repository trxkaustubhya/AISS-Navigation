# src/snap_to_graph2.py

import pickle
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from pyproj import Transformer


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# 🔥 FORCE FULL GRAPH (NO AUTO SWITCHING)
GRAPH_FILE = DATA_DIR / "nav_graph_texas.gpickle"

if not GRAPH_FILE.exists():
    raise FileNotFoundError(f"❌ Missing graph file: {GRAPH_FILE}")


# ============================================================
# LOAD GRAPH
# ============================================================

print("🚀 Loading routing graph:", GRAPH_FILE)

with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

print("✅ Graph loaded!")
print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())


# ============================================================
# BUILD KD TREE (FAST SNAP)
# ============================================================

def _build_tree():
    node_ids = list(G.nodes)

    coords = np.empty((len(node_ids), 2), dtype=np.float64)

    for i, nid in enumerate(node_ids):
        coords[i, 0] = float(G.nodes[nid]["x"])
        coords[i, 1] = float(G.nodes[nid]["y"])

    tree = cKDTree(coords)
    return tree, node_ids


_TREE, NODE_IDS = _build_tree()

print("✅ KDTree built for snapping")


# ============================================================
# SINGLE GLOBAL TRANSFORMER (FAST)
# ============================================================

TO_XY = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:3857",
    always_xy=True
)


# ============================================================
# SNAP FUNCTION
# ============================================================

def snap_to_graph(lon, lat):
    """
    Snap lon/lat (EPSG:4326) to nearest graph node.

    Returns:
        node_id (int)
        distance_m (float)
    """

    x, y = TO_XY.transform(lon, lat)

    dist, idx = _TREE.query((x, y), k=1)
    nearest_node = NODE_IDS[int(idx)]

    return nearest_node, float(dist)


# ============================================================
# OPTIONAL: REBUILD TREE IF GRAPH REPLACED
# ============================================================

def rebuild_tree(new_graph_file: Path = None):
    global G, _TREE, NODE_IDS

    if new_graph_file:
        with open(new_graph_file, "rb") as f:
            G = pickle.load(f)

    _TREE, NODE_IDS = _build_tree()
    print("✅ KDTree rebuilt. Nodes =", len(NODE_IDS))