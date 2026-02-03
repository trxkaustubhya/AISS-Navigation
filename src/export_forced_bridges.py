# src/export_forced_bridges.py
import pickle, json
from pathlib import Path
from pyproj import Transformer

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
IN = DATA / "nav_graph_texas.gpickle"
OUT = DATA / "forced_bridges.geojson"

print("Loading graph:", IN)
G = pickle.load(open(IN, "rb"))

to_ll = Transformer.from_crs("EPSG:3857", "EPSG:4326", always_xy=True)

features = []
threshold_m = 30000  # 30 km, tune as you like

for u, v, data in G.edges(data=True):
    if data.get("bridge"):
        w = data.get("weight", 0.0)
        if w >= threshold_m:
            x1, y1 = G.nodes[u]["x"], G.nodes[u]["y"]
            x2, y2 = G.nodes[v]["x"], G.nodes[v]["y"]
            lon1, lat1 = to_ll.transform(x1, y1)
            lon2, lat2 = to_ll.transform(x2, y2)
            features.append({
                "type": "Feature",
                "properties": {"u": u, "v": v, "weight_m": float(w)},
                "geometry": {"type": "LineString", "coordinates": [[lon1, lat1], [lon2, lat2]]}
            })

fc = {"type": "FeatureCollection", "features": features}
OUT.write_text(json.dumps(fc))
print("Wrote:", OUT, "features:", len(features))
