# snap_to_graph.py
import pickle
from scipy.spatial import cKDTree
from pyproj import Transformer

GRAPH_FILE = "../data/nav_graph.gpickle"

# Must match reproject_navigable.py
UTM_EPSG = "EPSG:32616"

# Load graph once
with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

# Extract node coordinates
node_ids = list(G.nodes)
coords = [(G.nodes[n]["x"], G.nodes[n]["y"]) for n in node_ids]

# Build KDTree
tree = cKDTree(coords)

# Coordinate transform
to_utm = Transformer.from_crs("EPSG:4326", UTM_EPSG, always_xy=True)

def snap_lonlat_to_node(lon, lat):
    """
    Returns nearest graph node ID to lon/lat
    """
    x, y = to_utm.transform(lon, lat)
    _, idx = tree.query((x, y))
    return node_ids[idx]
