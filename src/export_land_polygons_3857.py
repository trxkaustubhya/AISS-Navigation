import json
from pathlib import Path
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
from pyproj import Transformer


# -------------------------------------------------
# PATHS
# -------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Input land file (lat/lon)
LAND_LL = DATA_DIR / "land_polygons.geojson"

# Output projected land file (EPSG:3857)
LAND_3857 = DATA_DIR / "land_polygons_3857.geojson"


# -------------------------------------------------
# Transformer
# -------------------------------------------------
to_3857 = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:3857",
    always_xy=True
)


# -------------------------------------------------
# Reproject Geometry
# -------------------------------------------------
def reproject_geom(geom):
    """Convert lon/lat geometry → EPSG:3857"""

    if geom.geom_type == "Polygon":
        exterior = [to_3857.transform(x, y) for x, y in geom.exterior.coords]
        interiors = [
            [to_3857.transform(x, y) for x, y in ring.coords]
            for ring in geom.interiors
        ]
        return type(geom)(exterior, interiors)

    elif geom.geom_type == "MultiPolygon":
        return type(geom)([reproject_geom(g) for g in geom.geoms])

    return geom


# -------------------------------------------------
# MAIN
# -------------------------------------------------
print("🏝 Exporting land polygons...")

if not LAND_LL.exists():
    raise FileNotFoundError(
        f"❌ Missing input file: {LAND_LL}\n"
        "You must provide a land_polygons.geojson first."
    )

# Load land polygons
with open(LAND_LL) as f:
    data = json.load(f)

land_geoms = [shape(feat["geometry"]) for feat in data["features"]]

print("✅ Loaded land features:", len(land_geoms))

# Merge into one land mass
land_union = unary_union(land_geoms)

print("🗺 Reprojecting land → EPSG:3857 ...")
land_3857 = reproject_geom(land_union)

# Save output
out_geojson = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "properties": {},
            "geometry": mapping(land_3857)
        }
    ]
}

with open(LAND_3857, "w") as f:
    json.dump(out_geojson, f)

print("\n✅ DONE!")
print("Saved:", LAND_3857)
