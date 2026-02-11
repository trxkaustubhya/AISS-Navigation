
from osgeo import ogr
import os

ENC_PATH = "data/enc/US1AK90M/US1AK90M.000"   # <-- PUT REAL FILE HERE

print("File exists:", os.path.exists(ENC_PATH))

ds = ogr.Open(ENC_PATH)

if ds is None:
    print("❌ GDAL could not open dataset")
    exit()

print("✅ ENC opened successfully")
print("Layer count:", ds.GetLayerCount())

for i in range(ds.GetLayerCount()):
    layer = ds.GetLayer(i)
    print("Layer", i, ":", layer.GetName())