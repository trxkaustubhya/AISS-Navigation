import json
from osgeo import ogr
from shapely.geometry import shape
from shapely.ops import unary_union

ogr.UseExceptions()

# ----------------------------------------------------
# INPUT ENC FILE
# ----------------------------------------------------
enc_path = "../data/enc/US5TX24M.000"

ds = ogr.Open(enc_path)
if ds is None:
    raise RuntimeError("❌ Failed to open ENC file")

# ----------------------------------------------------
# STORAGE
# ----------------------------------------------------
land_polys = []
coastline_buffers = []
depth_polys = []

# ⚠️ ENC is usually lon/lat degrees, so buffering in meters is WRONG here
COAST_BUFFER_DEGREES = 0.0005   # ~50m approximation

# ----------------------------------------------------
# LOOP THROUGH LAYERS
# ----------------------------------------------------
for i in range(ds.GetLayerCount()):

    layer = ds.GetLayerByIndex(i)
    name = layer.GetName()

    layer.ResetReading()

    for feat in layer:

        geom = feat.GetGeometryRef()
        if geom is None:
            continue

        # ✅ Correct conversion OGR → Shapely
        try:
            shapely_geom = shape(json.loads(geom.ExportToJson()))
        except Exception as e:
            print("Skipping invalid geometry:", e)
            continue

        # ------------------------------------------------
        # Collect relevant layers
        # ------------------------------------------------
        if name == "LNDARE":
            land_polys.append(shapely_geom)

        elif name == "COALNE":
            # Buffer coastline line into polygon
            coastline_buffers.append(
                shapely_geom.buffer(COAST_BUFFER_DEGREES)
            )

        elif name == "DEPARE":
            depth_polys.append(shapely_geom)

# ----------------------------------------------------
# UNION SAFE
# ----------------------------------------------------
land_union = unary_union(land_polys + coastline_buffers) if (land_polys or coastline_buffers) else None
depth_union = unary_union(depth_polys) if depth_polys else None

# ----------------------------------------------------
# OUTPUT
# ----------------------------------------------------
print("\n==============================")
print("✅ EXTRACTION COMPLETE")
print("==============================")

print(f"Land polygons:        {len(land_polys)}")
print(f"Coastline buffers:    {len(coastline_buffers)}")
print(f"Depth polygons:       {len(depth_polys)}")

if land_union:
    print("Land union type:", land_union.geom_type)
else:
    print("❌ No land geometry extracted")

if depth_union:
    print("Depth union type:", depth_union.geom_type)
else:
    print("❌ No depth geometry extracted")
