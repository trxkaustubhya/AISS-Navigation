import pickle
import json
from shapely.geometry import LineString, mapping

GRAPH_FILE = "data/nav_graph_texas_main.gpickle"
OUT_FILE   = "data/bridge_edges.geojson"

print("Loading graph...")
with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

print("Exporting bridge edges...")

features = []
count = 0

for u, v, d in G.edges(data=True):

    if d.get("bridge") is True:

        x1, y1 = G.nodes[u]["x"], G.nodes[u]["y"]
        x2, y2 = G.nodes[v]["x"], G.nodes[v]["y"]

        line = LineString([(x1, y1), (x2, y2)])

        features.append({
            "type": "Feature",
            "geometry": mapping(line),
            "properties": {
                "bridge": True,
                "weight": float(d.get("weight", 0))
            }
        })

        count += 1

print("Bridge edges found:", count)

geojson = {
    "type": "FeatureCollection",
    "features": features
}

with open(OUT_FILE, "w") as f:
    json.dump(geojson, f)

print("✅ Saved:", OUT_FILE)
