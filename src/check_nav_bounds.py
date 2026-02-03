import geopandas as gpd

NAV_FILE = "data/navigable_water_ll.geojson"

print("Reading navigable water polygons...")
gdf = gpd.read_file(NAV_FILE)

minx, miny, maxx, maxy = gdf.total_bounds

print("\n📍 Bounding box of navigable water:")
print("min longitude:", minx)
print("max longitude:", maxx)
print("min latitude :", miny)
print("max latitude :", maxy)
