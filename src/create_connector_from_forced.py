#!/usr/bin/env python3
"""
Create a connector tile from forced_bridges.geojson.

- Reads data/forced_bridges.geojson (LineStrings in lon/lat)
- Projects endpoints to EPSG:3857
- Computes bbox and expands by buffer_km (default 50 km)
- Writes a recommended TILES entry (prints it)
- Optionally calls build_tile_grid.py and build_tile_graph.py to create the tile

Usage:
    python src/create_connector_from_forced.py --name sabine_auto --buffer_km 50 --build

Outputs:
 - prints a tiles_config snippet to paste into src/tiles_config.py
 - writes /data/tiles/grid_nodes_<name>.json and tile_<name>.gpickle if --build
"""

import json
from pathlib import Path
import argparse
from pyproj import Transformer
import math
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
TILES_DIR = DATA / "tiles"
FORCED = DATA / "forced_bridges.geojson"

def load_forced_geojson(path):
    j = json.loads(path.read_text())
    coords = []
    for feat in j.get("features", []):
        geom = feat.get("geometry", {})
        if geom.get("type") != "LineString":
            continue
        for lon, lat in geom.get("coordinates", []):
            coords.append((lon, lat))
    return coords

def lonlat_to_3857(points):
    tr = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
    return [tr.transform(lon, lat) for lon, lat in points]

def expand_bbox(minx, miny, maxx, maxy, expand_m):
    return (minx - expand_m, miny - expand_m, maxx + expand_m, maxy + expand_m)

def snap_bbox_to_step(minx, miny, maxx, maxy, step):
    # round outward to multiples of step (meters)
    minx_s = math.floor(minx / step) * step
    miny_s = math.floor(miny / step) * step
    maxx_s = math.ceil(maxx / step) * step
    maxy_s = math.ceil(maxy / step) * step
    return (minx_s, miny_s, maxx_s, maxy_s)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--name", default="sabine_auto", help="tile name to create")
    p.add_argument("--buffer_km", type=float, default=50.0, help="buffer around forced bridges (km)")
    p.add_argument("--step", type=int, default=900, help="grid step to snap bbox (m)")
    p.add_argument("--build", action="store_true", help="automatically call build_tile_grid.py and build_tile_graph.py")
    args = p.parse_args()

    if not FORCED.exists():
        print("Error: forced_bridges.geojson not found at", FORCED)
        sys.exit(1)

    pts_lonlat = load_forced_geojson(FORCED)
    if not pts_lonlat:
        print("Error: no coordinates found in", FORCED)
        sys.exit(1)

    pts_3857 = lonlat_to_3857(pts_lonlat)
    xs = [p[0] for p in pts_3857]
    ys = [p[1] for p in pts_3857]

    minx = min(xs); maxx = max(xs)
    miny = min(ys); maxy = max(ys)

    buf_m = args.buffer_km * 1000.0
    minx_b, miny_b, maxx_b, maxy_b = expand_bbox(minx, miny, maxx, maxy, buf_m)

    # Snap to step multiples for aesthetic/grid alignment
    minx_s, miny_s, maxx_s, maxy_s = snap_bbox_to_step(minx_b, miny_b, maxx_b, maxy_b, args.step)

    print("\n=== Connector tile suggestion ===")
    print("tile name:", args.name)
    print("buffer (km):", args.buffer_km)
    print("grid step (m):", args.step)
    print("raw bbox (EPSG:3857):")
    print("  minx:", round(minx,2), "miny:", round(miny,2))
    print("  maxx:", round(maxx,2), "maxy:", round(maxy,2))
    print("\nexpanded bbox (EPSG:3857):")
    print("  minx:", int(minx_b), "miny:",",", int(miny_b))
    print("  maxx:", int(maxx_b), "maxy:",",", int(maxy_b))
    print("\nsnapped bbox (EPSG:3857) -> use this in tiles_config.py:")
    print(f"  MIN_X: {int(minx_s)}")
    print(f"  MIN_Y: {int(miny_s)}")
    print(f"  MAX_X: {int(maxx_s)}")
    print(f"  MAX_Y: {int(maxy_s)}")
    print(f"  STEP: {args.step}")

    snippet = f'''
    "{args.name}": {{
        "MIN_X": {int(minx_s)},
        "MIN_Y": {int(miny_s)},
        "MAX_X": {int(maxx_s)},
        "MAX_Y": {int(maxy_s)},
        "STEP": {args.step}
    }},
    '''
    print("\nCopy this snippet into src/tiles_config.py inside the TILES dict (place between 'louisiana' and 'texas'):\n")
    print(snippet)

    if args.build:
        print("\n--- Building tile automatically ---")
        # ensure tiles dir exists
        TILES_DIR.mkdir(parents=True, exist_ok=True)

        # call build_tile_grid.py <name>
        print("Calling build_tile_grid.py", args.name)
        ret1 = subprocess.run([sys.executable, str(BASE / "src" / "build_tile_grid.py"), args.name])
        if ret1.returncode != 0:
            print("build_tile_grid.py failed (returncode)", ret1.returncode)
            sys.exit(2)

        print("Calling build_tile_graph.py", args.name)
        ret2 = subprocess.run([sys.executable, str(BASE / "src" / "build_tile_graph.py"), args.name])
        if ret2.returncode != 0:
            print("build_tile_graph.py failed (returncode)", ret2.returncode)
            sys.exit(3)

        print("✅ Tile built: data/tiles/tile_{}.gpickle".format(args.name))
        print("You still need to add the tile name to the merge chain in src/merge_all_tiles_to_texas.py (between louisiana and texas).")

    print("\nDone.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
