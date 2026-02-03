# snap_to_graph2.py
import pickle
from pathlib import Path
from scipy.spatial import cKDTree
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Prefer v2 main graph if available (you produced nav_graph_texas_main_v2.gpickle)
CANDIDATES = [
    DATA_DIR / "nav_graph_texas_main_v2.gpickle",
    DATA_DIR / "nav_graph_texas_main.gpickle",
    DATA_DIR / "nav_graph_texas.gpickle",
]

GRAPH_FILE = next((p for p in CANDIDATES if p.exists()), None)
if GRAPH_FILE is None:
    raise FileNotFoundError(
        "No graph file found. Expected one of: " + ", ".join(str(p) for p in CANDIDATES)
)

print("🚀 Loading NEW routing graph:", GRAPH_FILE)
with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)
print("✅ Graph loaded!")
print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())

# Build KDTree: coords array must exactly match the order of node_ids
def _build_tree():
    node_ids = list(G.nodes)
    coords = np.empty((len(node_ids), 2), dtype=np.float64)

    for i, nid in enumerate(node_ids):
        coords[i, 0] = float(G.nodes[nid]["x"])
        coords[i, 1] = float(G.nodes[nid]["y"])

    tree = cKDTree(coords)
    return tree, node_ids, coords

# Build once at import
_TREE, NODE_IDS, _COORDS = _build_tree()

# Use pyproj transformer elsewhere; this module returns distances in metres (EPSG:3857)
def snap_to_graph(lon, lat):
    """
    Snap lon,lat (EPSG:4326) to nearest graph node.

    Returns:
        node_id (int),
        distance_m (float)
    """
    # local import to avoid heavy imports unless used
    from pyproj import Transformer

    to_xy = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
    x, y = to_xy.transform(lon, lat)

    dist, idx = _TREE.query((x, y), k=1)
    nearest_node = NODE_IDS[int(idx)]
    return nearest_node, float(dist)

# helpful utility to rebuild KDTree if you overwrite the graph file at runtime
def rebuild_tree(new_graph_file: Path = None):
    global G, _TREE, NODE_IDS, _COORDS, GRAPH_FILE
    if new_graph_file:
        GRAPH_FILE = new_graph_file
        with open(GRAPH_FILE, "rb") as f:
            G = pickle.load(f)
    _TREE, NODE_IDS, _COORDS = _build_tree()
    print("✅ Rebuilt KDTree: nodes=", len(NODE_IDS))
