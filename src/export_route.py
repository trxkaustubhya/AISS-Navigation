import json
import pickle
from shapely.geometry import LineString

GRAPH_FILE = "../data/nav_graph.gpickle"

with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

def export_route(path, out_file):
    coords = [(G.nodes[n]["x"], G.nodes[n]["y"]) for n in path]

    line = LineString(coords)

    geojson = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {},
            "geometry": line.__geo_interface__
        }]
    }

    with open(out_file, "w") as f:
        json.dump(geojson, f)

    print("Route written:", out_file)
