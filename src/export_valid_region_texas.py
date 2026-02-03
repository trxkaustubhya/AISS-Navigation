import pickle
import json
import geopandas as gpd
from shapely.geometry import Point
from shapely.ops import unary_union

GRAPH_FILE = "data/nav_graph_texas_main.gpickle"
OUT_FILE   = "data/valid_region_texas.geojson"

print("Loading graph...")
with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

print("Graph loaded:", G.number_of_nodes(), "nodes")

# ------------------------------------------
# Convert nodes to points
# ------------------------------------------
print("Building point cloud...")

points = [
    Point(G.nodes[n]["x"], G.nodes[n]["y"])
    for n in list(G.nodes)[::200]   # sample every 200th node for speed
]

gdf = gpd.GeoDataFrame(geometry=points, crs="EPSG:3857")

print("Points used:", len(gdf))

# ------------------------------------------
# Create routing coverage polygon (concave hull approximation)
# ------------------------------------------
print("Computing coverage polygon...")

# Buffer outward then union (fast approximation)
poly = unary_union(gdf.geometry.buffer(2000)).buffer(0)

# Convert to GeoJSON
region = gpd.GeoDataFrame(geometry=[poly], crs="EPSG:3857")
region = region.to_crs("EPSG:4326")

region.to_file(OUT_FILE, driver="GeoJSON")

print("✅ Saved Texas valid routing region:", OUT_FILE)
