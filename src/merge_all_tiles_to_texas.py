# src/merge_all_tiles_to_texas.py

import pickle
import networkx as nx
from pathlib import Path
from scipy.spatial import cKDTree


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

def stitch_graphs(GA, GB,
                  seam_width=20000,
                  max_dist=8000,
                  step=10):

    print("\n🧩 Stitching graphs...")

    # Offset GB IDs
    offset = max(GA.nodes) + 1
    GB = nx.relabel_nodes(GB, {n: n + offset for n in GB.nodes})

    # --------------------------------------------------------
    # Bounds
    # --------------------------------------------------------
    minAx = min(GA.nodes[n]["x"] for n in GA.nodes)
    maxAx = max(GA.nodes[n]["x"] for n in GA.nodes)

    minBx = min(GB.nodes[n]["x"] for n in GB.nodes)
    maxBx = max(GB.nodes[n]["x"] for n in GB.nodes)

    minAy = min(GA.nodes[n]["y"] for n in GA.nodes)
    maxAy = max(GA.nodes[n]["y"] for n in GA.nodes)

    minBy = min(GB.nodes[n]["y"] for n in GB.nodes)
    maxBy = max(GB.nodes[n]["y"] for n in GB.nodes)

    overlap_w = min(maxAx, maxBx) - max(minAx, minBx)
    overlap_h = min(maxAy, maxBy) - max(minAy, minBy)

    print("🟦 Overlap width :", int(overlap_w))
    print("🟩 Overlap height:", int(overlap_h))

    # Compose graphs directly (FAST)
    G = nx.compose(GA, GB)

    if overlap_w <= 0 and overlap_h <= 0:
        print("❌ No overlap → tile stays separate")
        return G

    # --------------------------------------------------------
    # Choose stitching direction
    # --------------------------------------------------------
    if overlap_w > overlap_h:
        seam_axis = "X"
        seam_val = (max(minAx, minBx) + min(maxAx, maxBx)) / 2
        print(f"⚡ EAST-WEST stitching on X seam = {int(seam_val)}")

        seamA = [n for n in GA.nodes if abs(GA.nodes[n]["x"] - seam_val) < seam_width]
        seamB = [n for n in GB.nodes if abs(GB.nodes[n]["x"] - seam_val) < seam_width]

    else:
        seam_axis = "Y"
        seam_val = (max(minAy, minBy) + min(maxAy, maxBy)) / 2
        print(f"⚡ NORTH-SOUTH stitching on Y seam = {int(seam_val)}")

        seamA = [n for n in GA.nodes if abs(GA.nodes[n]["y"] - seam_val) < seam_width]
        seamB = [n for n in GB.nodes if abs(GB.nodes[n]["y"] - seam_val) < seam_width]

    print("Seam nodes A:", len(seamA))
    print("Seam nodes B:", len(seamB))

    if len(seamA) == 0 or len(seamB) == 0:
        print("⚠️ Seam empty → skipping stitching")
        return G

    # KDTree on seamB
    coordsB = [(GB.nodes[n]["x"], GB.nodes[n]["y"]) for n in seamB]
    tree = cKDTree(coordsB)

    bridges = 0

    for n1 in seamA[::step]:
        x1, y1 = GA.nodes[n1]["x"], GA.nodes[n1]["y"]
        dist, idx = tree.query((x1, y1), k=1)

        if dist < max_dist:
            n2 = seamB[idx]
            G.add_edge(n1, n2, weight=float(dist), bridge=True)
            bridges += 1

    print("✅ Seam bridges added:", bridges)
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

# ============================================================
# SAVE
# ============================================================

print("\n💾 Saving merged routing graph...")
pickle.dump(G, open(OUT_GRAPH, "wb"))

print("\n✅ FINAL GRAPH SAVED:", OUT_GRAPH)
print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())
