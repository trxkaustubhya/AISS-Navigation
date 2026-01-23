from osgeo import ogr
from shapely.geometry import shape, mapping, box
from shapely.ops import unary_union
import json
from pathlib import Path

ogr.UseExceptions()

# ============================================================
# CONFIG
# ============================================================

# ---- PROCESSING BBOX (lon/lat) ----
# ⚠️ IMPORTANT: change this to where you want routing
# Example: Florida / Gulf test area
MIN_LON, MIN_LAT = -82.0, 24.0
MAX_LON, MAX_LAT = -79.0, 27.0

PROCESS_BBOX = box(MIN_LON, MIN_LAT, MAX_LON, MAX_LAT)

# ---- Ship parameters ----
SHIP_DRAFT = 1.5
UKC = 0.5
REQUIRED_DEPTH = SHIP_DRAFT + UKC
COAST_BUFFER_METERS = 50

ENC_ROOT = "../data/enc"

OUT_SAFE = "../data/safe_water.geojson"
OUT_NAV = "../data/navigable_water.geojson"

# ============================================================
# UTILS
# ============================================================

def open_all_encs(enc_root):
    datasets = []
    for path in Path(enc_root).rglob("*.000"):
        print(f"Loading ENC: {path}")
        ds = ogr.Open(str(path))
        if ds:
            datasets.append(ds)
    if not datasets:
        raise RuntimeError("No ENC .000 files found")
    return datasets


def safe_union(geoms, chunk_size=200):
    """
    Union geometries in chunks to avoid GEOS hanging.
    This is CRITICAL for large ENC datasets.
    """
    if not geoms:
        return None

    chunks = []
    for i in range(0, len(geoms), chunk_size):
        chunk = geoms[i:i + chunk_size]
        try:
            chunks.append(unary_union(chunk))
        except Exception as e:
            print("⚠️ Union failed on chunk, skipping:", e)

    if not chunks:
        return None

    return unary_union(chunks)

# ============================================================
# LOAD ENCs
# ============================================================

enc_datasets = open_all_encs(ENC_ROOT)

land_polys = []
safe_depth_polys = []
corridor_polys = []

# ============================================================
# EXTRACT DATA
# ============================================================

for ds in enc_datasets:
    print(f"\nProcessing ENC: {ds.GetDescription()}")

    for i in range(ds.GetLayerCount()):
        layer = ds.GetLayerByIndex(i)
        layer.ResetReading()
        lname = layer.GetName()

        if lname not in ("LNDARE", "DEPARE", "DRGARE", "FAIRWY"):
            continue

        print(f"  Layer: {lname}")

        for feat in layer:
            geom = feat.GetGeometryRef()
            if geom is None:
                continue

            try:
                g = shape(json.loads(geom.ExportToJson()))
            except Exception:
                continue

            if g.is_empty or not g.intersects(PROCESS_BBOX):
                continue

            # -----------------------------
            if lname == "LNDARE":
                land_polys.append(g)

            elif lname == "DEPARE":
                d2 = feat.GetField("DRVAL2")
                if d2 is not None and d2 >= REQUIRED_DEPTH:
                    safe_depth_polys.append(g)

            elif lname in ("DRGARE", "FAIRWY"):
                # Treat corridors as navigable water
                corridor_polys.append(g)

# ============================================================
# VALIDATION
# ============================================================

if not safe_depth_polys and not corridor_polys:
    raise RuntimeError("❌ No navigable water polygons found")

# ============================================================
# UNION GEOMETRIES (SAFE)
# ============================================================

print("\nUnioning land polygons...")
land_mask = safe_union(land_polys)

print("Unioning safe depth polygons...")
safe_depth = safe_union(safe_depth_polys)

print("Unioning corridor polygons...")
corridors = safe_union(corridor_polys)

# Combine navigable sources
if safe_depth and corridors:
    safe_water = safe_depth.union(corridors)
elif safe_depth:
    safe_water = safe_depth
else:
    safe_water = corridors

# ============================================================
# EXPORT SAFE WATER
# ============================================================

with open(OUT_SAFE, "w") as f:
    json.dump({
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {
                "draft": SHIP_DRAFT,
                "ukc": UKC
            },
            "geometry": mapping(safe_water)
        }]
    }, f)

print(f"✅ Written: {OUT_SAFE}")

# ============================================================
# SUBTRACT LAND
# ============================================================

if land_mask:
    navigable_water = safe_water.difference(land_mask)
else:
    navigable_water = safe_water

print("Land mask type:", land_mask.geom_type if land_mask else "None")
print("Safe water type:", safe_water.geom_type)
print("Navigable water type:", navigable_water.geom_type)

# ============================================================
# EXPORT NAVIGABLE WATER
# ============================================================

with open(OUT_NAV, "w") as f:
    json.dump({
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {
                "draft": SHIP_DRAFT,
                "ukc": UKC
            },
            "geometry": mapping(navigable_water)
        }]
    }, f)

print(f"✅ Written: {OUT_NAV}")
print("\n🎉 build_navigable_water.py COMPLETED SUCCESSFULLY")
