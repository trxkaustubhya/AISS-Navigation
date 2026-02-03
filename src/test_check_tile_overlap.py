# src/check_tile_overlaps.py
from pathlib import Path
import importlib.util
import math

BASE = Path(__file__).resolve().parent.parent
CFG = BASE / "src" / "tiles_config.py"

# load TILES dict from tiles_config.py
spec = importlib.util.spec_from_file_location("tiles_config", str(CFG))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
TILES = getattr(mod, "TILES")

def bbox(tile):
    t = TILES[tile]
    return t["MIN_X"], t["MIN_Y"], t["MAX_X"], t["MAX_Y"]

def overlap_x(a, b):
    a_min,_,a_max,_ = bbox(a)
    b_min,_,b_max,_ = bbox(b)
    return min(a_max,b_max) - max(a_min,b_min)

tiles = list(TILES.keys())
print("Tiles found:", tiles)
print()
# check adjacent pairs in your merge order
chain = ["florida","gulf","panhandle","louisiana","sabine_auto","texas","texas_south","gulf_central","gulf_west"]
for i in range(len(chain)-1):
    a, b = chain[i], chain[i+1]
    ov = overlap_x(a,b)
    print(f"{a:12s} -> {b:12s}  overlap_x = {ov:,}  ({'OK' if ov>0 else 'NO OVERLAP'})")
