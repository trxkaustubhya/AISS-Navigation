import json
import pickle
import networkx as nx
from pathlib import Path
from scipy.spatial import cKDTree
import sys

from tiles_config import TILES  # ✅ tile definitions


# ----------------------------------------------------
# PATHS
# ----------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TILE_DIR = DATA_DIR / "tiles"

TILE_DIR.mkdir(exist_ok=True)


# ----------------------------------------------------
# Build Graph Tile
# ----------------------------------------------------
def build_tile_graph(tile_name):

    if tile_name not in TILES:
        raise ValueError(f"❌ Unknown tile name: {tile_name}")

    cfg = TILES[tile_name]
    step = cfg["STEP"]

    node_file = TILE_DIR / f"grid_nodes_{tile_name}.json"

    if not node_file.exists():
        raise FileNotFoundError(f"❌ Grid file missing: {node_file}")

    print(f"\n🚢 Building graph tile: {tile_name}")
    print("Loading nodes:", node_file)

    # Load nodes
    nodes = json.load(open(node_file))
    print("✅ Node count:", len(nodes))

    # KDTree for neighbor search
    coords = [(x, y) for x, y in nodes]
    tree = cKDTree(coords)

    # Graph init
    G = nx.Graph()

    # Add nodes with coordinates
    for i, (x, y) in enumerate(nodes):
        G.add_node(i, x=x, y=y)

    # Neighbor connection parameters
    MAX_DIST = step * 1.6
    K_NEIGHBORS = 9

    print("Connecting neighbors...")
    print("Step:", step, " MaxDist:", MAX_DIST)

    # Add edges
    for i, (x, y) in enumerate(nodes):

        dists, idxs = tree.query((x, y), k=K_NEIGHBORS)

        for dist, j in zip(dists[1:], idxs[1:]):
            if dist <= MAX_DIST:
                G.add_edge(i, j, weight=float(dist))

    print("✅ Graph nodes:", G.number_of_nodes())
    print("✅ Graph edges:", G.number_of_edges())

    # Save tile graph
    out_graph = TILE_DIR / f"tile_{tile_name}.gpickle"

    with open(out_graph, "wb") as f:
        pickle.dump(G, f)

    print("✅ Written:", out_graph)


# ----------------------------------------------------
# CLI Entry
# ----------------------------------------------------
if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Usage: python build_tile_graph.py <tile_name>")
        sys.exit(1)

    tile_name = sys.argv[1]
    build_tile_graph(tile_name)
