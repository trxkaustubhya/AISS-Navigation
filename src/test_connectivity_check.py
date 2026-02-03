import pickle
import networkx as nx

GRAPH_FILE = "data/nav_graph_texas.gpickle"

print("Loading graph...")
with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())

print("\nFinding connected components...")

components = list(nx.connected_components(G))

print("Total components:", len(components))

# Largest component
largest = max(components, key=len)

print("Largest component size:", len(largest))

percent = 100 * len(largest) / G.number_of_nodes()
print(f"Largest component covers: {percent:.2f}% of graph")

# Pick two nodes inside largest component
largest_nodes = list(largest)

start = largest_nodes[0]
goal  = largest_nodes[-1]

print("\nTesting shortest path inside largest component...")
path = nx.shortest_path(G, start, goal, weight="weight")

print("✅ Path exists!")
print("Path length:", len(path))
