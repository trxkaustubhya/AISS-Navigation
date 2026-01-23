from osgeo import ogr
from shapely.geometry import shape
from shapely.ops import unary_union

ogr.UseExceptions()

enc_path = "../data/enc/US5TX24M.000"

'''
Ship type: small coastal craft
Draft: 1.5 m
UKC: 0.5 m
Required depth: 2.0 m
'''

SHIP_DRAFT = 1.5
UKC = 0.5
REQUIRED_DEPTH = SHIP_DRAFT + UKC   # 2.0 m



ds = ogr.Open(enc_path)

safe_depth_polys = []

for i in range(ds.GetLayerCount()):
    layer = ds.GetLayerByIndex(i)

    if layer.GetName() != "DEPARE":
        continue

    for feat in layer:
        geom = feat.GetGeometryRef()
        if geom is None:
            continue

        drval1 = feat.GetField("DRVAL1")
        drval2 = feat.GetField("DRVAL2")

        # ENC sometimes uses only DRVAL1
        max_depth = drval2 if drval2 is not None else drval1
        if max_depth is None:
            continue

        if max_depth < REQUIRED_DEPTH:
            continue

        safe_depth_polys.append(
            shape(eval(geom.ExportToJson()))
        )

safe_water = unary_union(safe_depth_polys)

print("Ship draft:", SHIP_DRAFT)
print("Required depth:", REQUIRED_DEPTH)
print("Safe depth polygons:", len(safe_depth_polys))
print("Safe water geometry type:", safe_water.geom_type)
