from osgeo import ogr

ogr.UseExceptions()

ds = ogr.Open("../data/enc/US5TX24M.000")

values = set()

for i in range(ds.GetLayerCount()):
    layer = ds.GetLayerByIndex(i)
    if layer.GetName() != "DEPARE":
        continue

    for f in layer:
        values.add((f.GetField("DRVAL1"), f.GetField("DRVAL2")))

print("Unique depth ranges:")
for v in sorted(values):
    print(v)
