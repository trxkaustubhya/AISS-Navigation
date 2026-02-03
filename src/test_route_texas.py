import pickle
import networkx as nx

GRAPH_FILE = "data/nav_graph_texas.gpickle"

print("Loading graph...")
with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())

# Pick two far nodes (example)
start = list(G.nodes)[1000]
goal  = list(G.nodes)[-1000]

print("Testing path...")
path = nx.shortest_path(G, start, goal, weight="weight")

print("✅ Path exists!")
print("Path length:", len(path))
