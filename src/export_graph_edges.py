import pickle
import json
from pathlib import Path
from pyproj import Transformer

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
GRAPH_FILE = DATA_DIR / "nav_graph.gpickle"
OUT_FILE   = DATA_DIR / "graph_edges.geojson"

print("Loading graph...")
G = pickle.load(open(GRAPH_FILE, "rb"))

to_ll = Transformer.from_crs("EPSG:3857", "EPSG:4326", always_xy=True)

features = []
count = 0

for u, v in G.edges():
    x1, y1 = G.nodes[u]["x"], G.nodes[u]["y"]
    x2, y2 = G.nodes[v]["x"], G.nodes[v]["y"]

    lon1, lat1 = to_ll.transform(x1, y1)
    lon2, lat2 = to_ll.transform(x2, y2)

    features.append({
        "type": "Feature",
        "geometry": {
            "type": "LineString",
            "coordinates": [[lon1, lat1], [lon2, lat2]]
        }
    })

    count += 1
    if count > 50000:
        break

geojson = {
    "type": "FeatureCollection",
    "features": features
}

json.dump(geojson, open(OUT_FILE, "w"))

print("✅ Written:", OUT_FILE)
print("Edges exported:", len(features))
