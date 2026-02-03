import geopandas as gpd
from pathlib import Path
import requests
import zipfile
import os

# -------------------------------------------------
# PATHS
# -------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

ZIP_URL = "https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_land.zip"

ZIP_FILE = DATA_DIR / "ne_land.zip"
OUT_FILE = DATA_DIR / "land_polygons.geojson"

TMP_DIR = DATA_DIR / "ne_land_tmp"


# -------------------------------------------------
# DOWNLOAD
# -------------------------------------------------
print("🌍 Downloading Natural Earth land polygons...")

if not ZIP_FILE.exists():
    r = requests.get(ZIP_URL)
    ZIP_FILE.write_bytes(r.content)
    print("✅ Downloaded:", ZIP_FILE)
else:
    print("✅ Already downloaded:", ZIP_FILE)


# -------------------------------------------------
# UNZIP
# -------------------------------------------------
print("📦 Extracting shapefile...")

if TMP_DIR.exists():
    import shutil
    shutil.rmtree(TMP_DIR)

TMP_DIR.mkdir()

with zipfile.ZipFile(ZIP_FILE, "r") as z:
    z.extractall(TMP_DIR)

print("✅ Extracted to:", TMP_DIR)


# -------------------------------------------------
# LOAD SHAPEFILE
# -------------------------------------------------
shp_file = list(TMP_DIR.glob("*.shp"))[0]

print("🗺 Loading shapefile:", shp_file)

gdf = gpd.read_file(shp_file)

print("✅ Land polygons loaded:", len(gdf))


# -------------------------------------------------
# SAVE AS GEOJSON
# -------------------------------------------------
print("💾 Saving GeoJSON...")

gdf.to_file(OUT_FILE, driver="GeoJSON")

print("\n✅ DONE!")
print("Saved:", OUT_FILE)
