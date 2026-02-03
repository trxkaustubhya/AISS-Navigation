# src/debug_seam_pair.py
import pickle
import numpy as np
from pathlib import Path
from scipy.spatial import cKDTree

BASE = Path(__file__).resolve().parent.parent
TILE_DIR = BASE / "data" / "tiles"

def load_tile(name):
    return pickle.load(open(TILE_DIR / f"tile_{name}.gpickle","rb"))

def analyze_pair(a_name, b_name, sample_step=1):
    GA = load_tile(a_name)
    GB = load_tile(b_name)

    # coords arrays (use original node ids)
    coordsA = np.array([(GA.nodes[n]["x"], GA.nodes[n]["y"]) for n in GA.nodes])
    coordsB = np.array([(GB.nodes[n]["x"], GB.nodes[n]["y"]) for n in GB.nodes])

    print(f"\nPAIR: {a_name} -> {b_name}")
    print(f"A X range: {coordsA[:,0].min():.0f} → {coordsA[:,0].max():.0f}")
    print(f"B X range: {coordsB[:,0].min():.0f} → {coordsB[:,0].max():.0f}")

    overlap_minx = max(coordsA[:,0].min(), coordsB[:,0].min())
    overlap_maxx = min(coordsA[:,0].max(), coordsB[:,0].max())
    print("overlap X:", overlap_minx, "→", overlap_maxx, "width:", overlap_maxx - overlap_minx)

    # try several seam_widths
    for seam_w in [20000, 40000, 80000, 160000]:
        seamA_idx = np.where(np.abs(coordsA[:,0] - (overlap_minx+overlap_maxx)/2) < seam_w)[0]
        seamB_idx = np.where(np.abs(coordsB[:,0] - (overlap_minx+overlap_maxx)/2) < seam_w)[0]
        print(f"seam_w={seam_w/1000:.0f}km: seamA {len(seamA_idx)} nodes, seamB {len(seamB_idx)} nodes")

    # KDTree nearest neighbour (coarse sampling)
    treeB = cKDTree(coordsB)
    min_d = 1e12
    min_pair = None
    for i in range(0, len(coordsA), max(1, sample_step)):
        d, idx = treeB.query(coordsA[i], k=1)
        if d < min_d:
            min_d = d
            min_pair = (coordsA[i], coordsB[idx])
    print("Closest A↔B distance (m):", min_d, "closest pair:", min_pair)

if __name__ == "__main__":
    # change these names to whichever pair you want to debug
    analyze_pair("gulf_central", "gulf_west")
    analyze_pair("sabine_auto", "texas")
