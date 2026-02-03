import geopandas as gpd
from shapely.ops import unary_union
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

ENC_FILE = DATA_DIR / "navigable_water_3857_expanded.geojson"

OUT_FILE = DATA_DIR / "navigable_water_clean.geojson"

print("🌊 Loading ENC water...")
water = gpd.read_file(ENC_FILE)

print("🌍 Loading world land mask...")
land = gpd.read_file(
    "https://naturalearth.s3.amazonaws.com/110m_physical/ne_110m_land.zip"
)

# Merge all land into one polygon
land_union = unary_union(land.geometry)

print("✂️ Removing land from water polygons...")

water["geometry"] = water.geometry.apply(lambda g: g.difference(land_union))

water = water[~water.is_empty]

print("✅ Clean water polygons:", len(water))

water.to_file(OUT_FILE, driver="GeoJSON")

print("✅ Saved:", OUT_FILE)
