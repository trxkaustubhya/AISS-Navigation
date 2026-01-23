from osgeo import ogr
from shapely.geometry import shape
from shapely.ops import unary_union

ogr.UseExceptions()

enc_path = "../data/enc/US5TX24M.000"

ds = ogr.Open(enc_path)

land_polys = []
coastline_buffers = []
depth_polys = []

COAST_BUFFER_METERS = 50  # safety buffer (can tune later)

for i in range(ds.GetLayerCount()):
    layer = ds.GetLayerByIndex(i)
    name = layer.GetName()

    for feat in layer:
        geom = feat.GetGeometryRef()
        if geom is None:
            continue

        shapely_geom = shape(eval(geom.ExportToJson()))

        if name == "LNDARE":
            land_polys.append(shapely_geom)

        elif name == "COALNE":
            # Buffer coastline line into a polygon
            coastline_buffers.append(shapely_geom.buffer(COAST_BUFFER_METERS))

        elif name == "DEPARE":
            depth_polys.append(shapely_geom)

land_union = unary_union(land_polys + coastline_buffers)
depth_union = unary_union(depth_polys)

print(f"Land polygons: {len(land_polys)}")
print(f"Coastline buffers: {len(coastline_buffers)}")
print(f"Depth polygons: {len(depth_polys)}")

print("Land union type:", land_union.geom_type)
print("Depth union type:", depth_union.geom_type)
