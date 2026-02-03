import json
from pathlib import Path
from shapely.geometry import shape, Point, box
from shapely.ops import unary_union
from shapely.prepared import prep
import sys

from tiles_config import TILES


# ----------------------------
# PATHS
# ----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TILE_DIR = DATA_DIR / "tiles"
TILE_DIR.mkdir(exist_ok=True)

# ✅ Open water polygons
NAV_FILE = DATA_DIR / "navigable_water_3857_expanded.geojson"

# ✅ Land polygons (must exist)
LAND_FILE = DATA_DIR / "land_polygons_3857.geojson"


# ----------------------------
# Build Tile Grid
# ----------------------------
def build_tile(tile_name):

    if tile_name not in TILES:
        raise ValueError(f"❌ Unknown tile name: {tile_name}")

    cfg = TILES[tile_name]

    minx = cfg["MIN_X"]
    miny = cfg["MIN_Y"]
    maxx = cfg["MAX_X"]
    maxy = cfg["MAX_Y"]

    # ✅ Keep spacing reasonable
    step = max(cfg["STEP"], 1200)

    bbox = box(minx, miny, maxx, maxy)

    print(f"\n🟦 Building grid tile: {tile_name}")
    print("Bounding box:", bbox.bounds)
    print("Grid step:", step)

    # ----------------------------
    # Load NAVIGABLE WATER
    # ----------------------------
    with open(NAV_FILE) as f:
        nav_data = json.load(f)

    print("🌊 Loading navigable water polygons...")

    nav_geoms = [shape(feat["geometry"]) for feat in nav_data["features"]]
    nav_union = unary_union(nav_geoms)

    # Clip to tile bbox
    nav_union = nav_union.intersection(bbox)

    if nav_union.is_empty:
        print("⚠️ No navigable water inside this tile!")
        return

    # ----------------------------
    # Load LAND POLYGONS
    # ----------------------------
    with open(LAND_FILE) as f:
        land_data = json.load(f)

    print("🏝 Loading land polygons...")

    land_geoms = [shape(feat["geometry"]) for feat in land_data["features"]]
    land_union = unary_union(land_geoms)

    # Clip land to bbox
    land_union = land_union.intersection(bbox)

    # ----------------------------
    # ✅ FINAL WATER = WATER − LAND
    # ----------------------------
    print("✂️ Removing land from navigable water...")

    water_clean = nav_union.difference(land_union)

    if water_clean.is_empty:
        print("⚠️ Tile becomes empty after removing land!")
        return

    water_prep = prep(water_clean)

    # ----------------------------
    # Generate grid nodes
    # ----------------------------
    nodes = []

    x = minx
    while x <= maxx:
        y = miny
        while y <= maxy:

            pt = Point(x, y)

            # ✅ Only true open water remains
            if water_prep.covers(pt):
                nodes.append([x, y])

            y += step
        x += step

    # ----------------------------
    # Save nodes
    # ----------------------------
    out_file = TILE_DIR / f"grid_nodes_{tile_name}.json"

    with open(out_file, "w") as f:
        json.dump(nodes, f)

    print("✅ Grid nodes:", len(nodes))
    print("✅ Written:", out_file)


# ----------------------------
# CLI Entry
# ----------------------------
if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Usage: python build_tile_grid.py <tile_name>")
        sys.exit(1)

    tile_name = sys.argv[1]
    build_tile(tile_name)
