import pickle
import networkx as nx
from pathlib import Path
from scipy.spatial import cKDTree

import geopandas as gpd
from shapely.geometry import LineString
from shapely.ops import unary_union


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TILE_DIR = DATA_DIR / "tiles"

OUT_GRAPH = DATA_DIR / "nav_graph_merged.gpickle"
NAV_WATER_FILE = DATA_DIR / "navigable_water_3857.geojson"


# ============================================================
# LOAD GRAPH (supports both naming styles)
# ============================================================

def load_graph(name):
    candidates = [
        TILE_DIR / f"tile_{name}.gpickle",
        TILE_DIR / f"nav_graph_{name}.gpickle"
    ]

    for file in candidates:
        if file.exists():
            print("✅ Loading:", file.name)
            with open(file, "rb") as f:
                return pickle.load(f)

    raise FileNotFoundError(f"No graph found for tile '{name}'")


# ============================================================
# BBOX HELPER
# ============================================================

def bbox(G):
    xs = [G.nodes[n]["x"] for n in G.nodes]
    ys = [G.nodes[n]["y"] for n in G.nodes]
    return min(xs), min(ys), max(xs), max(ys)


# ============================================================
# MAIN
# ============================================================

print("\n🔗 Loading Florida tile...")
G1 = load_graph("florida")

print("\n🔗 Loading Gulf tile...")
G2 = load_graph("gulf")


# ----------------------------
# Print bounding boxes
# ----------------------------
print("\n📦 Florida bbox:", bbox(G1))
print("📦 Gulf bbox:   ", bbox(G2))


# ----------------------------
# Offset node IDs for Gulf
# ----------------------------
offset = max(G1.nodes) + 1
mapping = {n: n + offset for n in G2.nodes}
G2 = nx.relabel_nodes(G2, mapping)

print("\n✅ Node offset applied:", offset)


# ----------------------------
# Merge graphs (raw compose)
# ----------------------------
print("\n🧩 Merging graphs...")
G = nx.compose(G1, G2)
print("Merged nodes:", G.number_of_nodes())


# ============================================================
# LOAD NAVIGABLE WATER POLYGONS
# ============================================================

print("\n🌊 Loading navigable water polygons...")
water_gdf = gpd.read_file(NAV_WATER_FILE)
water_union = unary_union(water_gdf.geometry)

print("✅ Water union ready")


# ============================================================
# ✅ OPTIMIZED OVERLAP SEAM STITCHING
# ============================================================

print("\n🟦 Detecting overlap region...")

# Compute overlap range in X
OVERLAP_MINX = max(
    min(G.nodes[n]["x"] for n in G1.nodes),
    min(G.nodes[n]["x"] for n in G2.nodes)
)

OVERLAP_MAXX = min(
    max(G.nodes[n]["x"] for n in G1.nodes),
    max(G.nodes[n]["x"] for n in G2.nodes)
)

print("🟦 Overlap X range:", OVERLAP_MINX, "→", OVERLAP_MAXX)


# ----------------------------
# Stitch ONLY near seam center
# ----------------------------

SEAM_X = (OVERLAP_MINX + OVERLAP_MAXX) / 2

SEAM_WIDTH = 5000   # only nodes within ±5 km of seam
MAX_DIST   = 2000   # max bridge distance (2 km)
STEP       = 20     # connect only every 20th node for speed

print("\n⚡ Seam stitching parameters:")
print("   Seam X:", SEAM_X)
print("   Seam width:", SEAM_WIDTH, "m")
print("   Max bridge dist:", MAX_DIST, "m")
print("   Node sampling step:", STEP)


# ----------------------------
# Select seam nodes only (FAST)
# ----------------------------

fl_seam_nodes = [
    n for n in G1.nodes
    if abs(G.nodes[n]["x"] - SEAM_X) < SEAM_WIDTH
]

gf_seam_nodes = [
    n for n in G2.nodes
    if abs(G.nodes[n]["x"] - SEAM_X) < SEAM_WIDTH
]

print("\nFlorida seam nodes:", len(fl_seam_nodes))
print("Gulf seam nodes:   ", len(gf_seam_nodes))


# ----------------------------
# Build KDTree on Gulf seam nodes
# ----------------------------

gf_coords = [
    (G.nodes[n]["x"], G.nodes[n]["y"])
    for n in gf_seam_nodes
]

tree = cKDTree(gf_coords)


# ----------------------------
# Stitch graphs efficiently
# ----------------------------

print("\n🌉 Stitching Florida ↔ Gulf along seam...")

bridge_count = 0

# Only sample every STEP nodes for speed
for n1 in fl_seam_nodes[::STEP]:

    x1, y1 = G.nodes[n1]["x"], G.nodes[n1]["y"]

    # nearest Gulf seam node
    dist, idx = tree.query((x1, y1), k=1)

    if dist < MAX_DIST:

        n2 = gf_seam_nodes[idx]
        x2, y2 = G.nodes[n2]["x"], G.nodes[n2]["y"]

        line = LineString([(x1, y1), (x2, y2)])

        # Water safety check with small tolerance
        if water_union.buffer(50).contains(line):
            G.add_edge(n1, n2, weight=dist, bridge=True)
            bridge_count += 1


print("\n✅ Seam stitching bridges added:", bridge_count)


# ============================================================
# SAVE MERGED GRAPH
# ============================================================

print("\n💾 Saving merged graph...")

with open(OUT_GRAPH, "wb") as f:
    pickle.dump(G, f)

print("\n✅ Final merged graph saved:", OUT_GRAPH)
