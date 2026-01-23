# debug_components.py
import pickle
import networkx as nx

with open("../data/nav_graph.gpickle", "rb") as f:
    G = pickle.load(f)

components = list(nx.connected_components(G))
sizes = sorted([len(c) for c in components], reverse=True)

print("Total components:", len(components))
print("Largest component size:", sizes[0])
print("Second largest:", sizes[1] if len(sizes) > 1 else None)
