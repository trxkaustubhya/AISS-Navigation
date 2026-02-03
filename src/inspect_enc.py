from osgeo import ogr

ogr.UseExceptions()

enc_path = "../data/enc/US5TX24M.000"

ds = ogr.Open(enc_path)
if ds is None:
    raise RuntimeError("❌ Failed to open ENC")

print("✅ Number of layers:", ds.GetLayerCount())

all_layers = []

for i in range(ds.GetLayerCount()):
    layer = ds.GetLayerByIndex(i)
    layer_name = layer.GetName()
    feature_count = layer.GetFeatureCount()

    print(f"\nLayer {i}: {layer_name} ({feature_count} features)")

    all_layers.append(layer_name)

print("\n==============================")
print("✅ UNIQUE ENC OBJECT CLASSES")
print("==============================")

for name in sorted(set(all_layers)):
    print(name)
