import math
import json
import pickle
import networkx as nx
from pathlib import Path

# Load graph
graph_path = Path("../data/nav_graph.pkl")
with open(graph_path, "rb") as f:
    G = pickle.load(f)

print("Total graph nodes:", G.number_of_nodes())

# Find connected components
components = list(nx.connected_components(G))
components = sorted(components, key=len, reverse=True)

print("Connected components:", len(components))
print("Largest component size:", len(components[0]))

# Use the largest connected navigable region
component = components[0]
subG = G.subgraph(component).copy()

nodes = list(subG.nodes)

# Pick start & end far apart within SAME component
start = nodes[0]
end = nodes[len(nodes) // 2]

def heuristic(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

path = nx.astar_path(subG, start, end, heuristic=heuristic, weight="weight")

print("Route nodes:", len(path))

with open("../data/route_utm.json", "w") as f:
    json.dump(path, f)

print("Written: data/route_utm.json")
