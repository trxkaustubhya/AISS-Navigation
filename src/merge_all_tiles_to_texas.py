# src/merge_all_tiles_to_texas.py

import pickle
import networkx as nx
from pathlib import Path
from scipy.spatial import cKDTree
from math import sqrt


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TILE_DIR = DATA_DIR / "tiles"

OUT_GRAPH = DATA_DIR / "nav_graph_texas.gpickle"


# ============================================================
# LOAD TILE
# ============================================================

def load_tile(name):
    file = TILE_DIR / f"tile_{name}.gpickle"
    if not file.exists():
        raise FileNotFoundError(f"❌ Missing tile: {file}")

    print("✅ Loading:", file.name)
    return pickle.load(open(file, "rb"))


# ============================================================
# FAST STITCH ONLY (NO IDENTICAL MERGE FOR BIG TILES)
# ============================================================

def stitch_graphs(GA, GB, max_dist=1500):
    """
    Controlled stitching:
    Each node in GA connects to its single nearest
    node in GB if within max_dist.
    """

    print("\n🧩 Stitching graphs (controlled mode)...")

    # Offset GB IDs
    offset = max(GA.nodes) + 1
    GB = nx.relabel_nodes(GB, {n: n + offset for n in GB.nodes})

    G = nx.compose(GA, GB)

    nodesB = list(GB.nodes)
    coordsB = [(GB.nodes[n]["x"], GB.nodes[n]["y"]) for n in nodesB]
    treeB = cKDTree(coordsB)

    bridges = 0

    for nA in GA.nodes:
        xA = GA.nodes[nA]["x"]
        yA = GA.nodes[nA]["y"]

        dist, idx = treeB.query((xA, yA), k=1)

        if dist < max_dist:
            nB = nodesB[idx]

            if not G.has_edge(nA, nB):
                G.add_edge(nA, nB, weight=float(dist), bridge=True)
                bridges += 1

    print("✅ Bridges added:", bridges)
    return G

# ============================================================
# TILE MERGE CHAIN
# ============================================================

tile_chain = [
    "florida",
    "gulf",
    "panhandle",
    "louisiana",
    "sabine_auto",
    "texas",
    "texas_offshore",
    "texas_south",
    "gulf_central",
    "gulf_west"
]

print("\n🚀 Merging tiles westward:")
print(" → ".join(tile_chain))

G = load_tile(tile_chain[0])

for name in tile_chain[1:]:
    print("\n==============================")
    print("➡️ Next tile:", name)

    G_next = load_tile(name)
    G = stitch_graphs(G, G_next)
    print("🔍 Checking components...")


    components = list(nx.connected_components(G))

    print("Components:", len(components))

    if len(components) > 1:
        print("⚡ Healing disconnected components...")

        # Sort largest first
        components.sort(key=len, reverse=True)

        main_comp = components[0]
        main_nodes = list(main_comp)

        # Build KDTree on main component
        main_coords = [(G.nodes[n]["x"], G.nodes[n]["y"]) for n in main_nodes]
        tree = cKDTree(main_coords)

        healed = 0

        for comp in components[1:]:

            comp_nodes = list(comp)
            n1 = comp_nodes[0]   # take one node from small comp

            x1 = G.nodes[n1]["x"]
            y1 = G.nodes[n1]["y"]

            dist, idx = tree.query((x1, y1), k=1)

            n2 = main_nodes[idx]

            G.add_edge(n1, n2, weight=float(dist), bridge=True)
            healed += 1

        print("✅ Components healed:", healed)

# ============================================================
# SAVE
# ============================================================

print("\n💾 Saving merged routing graph...")
pickle.dump(G, open(OUT_GRAPH, "wb"))

print("\n✅ FINAL GRAPH SAVED:", OUT_GRAPH)
print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())
