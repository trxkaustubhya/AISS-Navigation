'''
import pickle
from scipy.spatial import cKDTree
from pyproj import Transformer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

GRAPH_FILE = DATA_DIR / "nav_graph.gpickle"

print("Loading graph:", GRAPH_FILE)

with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

node_ids = list(G.nodes)
coords = [(G.nodes[n]["x"], G.nodes[n]["y"]) for n in node_ids]

tree = cKDTree(coords)

to_3857 = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)

def snap_lonlat_to_node(lon, lat):
    x, y = to_3857.transform(lon, lat)
    _, idx = tree.query((x, y))
    return node_ids[idx]
'''

import pickle
import numpy as np
from scipy.spatial import cKDTree
from pyproj import Transformer
from pathlib import Path

# ----------------------------------------------------
# Paths
# ----------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# ✅ Load the Texas-wide MAIN routing graph
GRAPH_FILE = DATA_DIR / "nav_graph_texas_main.gpickle"

print("\n✅ Loading routing graph:", GRAPH_FILE)

with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

print("✅ Graph loaded:")
print("   Nodes:", G.number_of_nodes())
print("   Edges:", G.number_of_edges())


# ----------------------------------------------------
# Build KDTree for snapping
# ----------------------------------------------------
node_ids = list(G.nodes)

coords = np.array([
    (G.nodes[n]["x"], G.nodes[n]["y"])
    for n in node_ids
])

tree = cKDTree(coords)

print("✅ KDTree built for snapping")


# ----------------------------------------------------
# Coordinate transformer (Leaflet lon/lat → Graph meters)
# ----------------------------------------------------
to_3857 = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:3857",
    always_xy=True
)


# ----------------------------------------------------
# Snap function
# ----------------------------------------------------
def snap_lonlat_to_node(lon, lat):
    """
    Convert lon/lat click into nearest routing node ID
    """

    # Convert to EPSG:3857 meters
    x, y = to_3857.transform(lon, lat)

    # Nearest node lookup
    dist, idx = tree.query((x, y), k=1)

    nearest_node = node_ids[idx]

    return nearest_node
