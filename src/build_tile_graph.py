import json
import pickle
import networkx as nx
from pathlib import Path
import sys
from math import sqrt
from scipy.spatial import cKDTree

from tiles_config import TILES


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

    # ------------------------------------------------
    # Load nodes
    # ------------------------------------------------
    nodes = json.load(open(node_file))
    print("✅ Node count:", len(nodes))

    # ------------------------------------------------
    # Build index
    # ------------------------------------------------
    coord_to_idx = {(x, y): i for i, (x, y) in enumerate(nodes)}

    # ------------------------------------------------
    # Graph init
    # ------------------------------------------------
    G = nx.Graph()

    for i, (x, y) in enumerate(nodes):
        G.add_node(i, x=x, y=y)

    # ------------------------------------------------
    # 8-connected grid
    # ------------------------------------------------
    NEIGHBOR_OFFSETS = [
        ( step,  0),
        (-step,  0),
        ( 0,  step),
        ( 0, -step),
        ( step,  step),
        ( step, -step),
        (-step,  step),
        (-step, -step),
    ]

    print("Connecting 8-grid neighbors...")

    for i, (x, y) in enumerate(nodes):
        for dx, dy in NEIGHBOR_OFFSETS:
            nbr = (x + dx, y + dy)
            j = coord_to_idx.get(nbr)

            if j is None:
                continue

            dist = sqrt(dx * dx + dy * dy)
            G.add_edge(i, j, weight=dist)

    print("Edges after 8-grid:", G.number_of_edges())

    # ------------------------------------------------
    # HEAL SMALL GAPS (controlled)
    # ------------------------------------------------
    print("Healing small proximity gaps...")

    coords = [(x, y) for x, y in nodes]
    tree = cKDTree(coords)

    MAX_HEAL_DIST = step * 1.45
    MAX_EXTRA_NEIGHBORS = 4   # prevents over-connection

    added = 0

    for i, (x, y) in enumerate(nodes):

        # Find nearby nodes
        idxs = tree.query_ball_point((x, y), r=MAX_HEAL_DIST)

        extra_count = 0

        for j in idxs:
            if i == j:
                continue

            if G.has_edge(i, j):
                continue

            dx = nodes[j][0] - x
            dy = nodes[j][1] - y
            dist = sqrt(dx * dx + dy * dy)

            if dist <= MAX_HEAL_DIST:
                G.add_edge(i, j, weight=dist)
                added += 1
                extra_count += 1

            if extra_count >= MAX_EXTRA_NEIGHBORS:
                break

    print("Healing edges added:", added)
    print("Total edges:", G.number_of_edges())

    # ------------------------------------------------
    # SAVE
    # ------------------------------------------------
    out_graph = TILE_DIR / f"tile_{tile_name}.gpickle"

    with open(out_graph, "wb") as f:
        pickle.dump(G, f)

    print("✅ Written:", out_graph)


# ----------------------------------------------------
# CLI
# ----------------------------------------------------
if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Usage: python build_tile_graph.py <tile_name>")
        sys.exit(1)

    tile_name = sys.argv[1]
    build_tile_graph(tile_name)