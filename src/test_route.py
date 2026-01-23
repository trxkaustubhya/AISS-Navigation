import pickle
import random
import networkx as nx
from route_solver import compute_route

with open("../data/nav_graph.gpickle", "rb") as f:
    G = pickle.load(f)

lcc = max(nx.connected_components(G), key=len)
nodes = list(lcc)

start = random.choice(nodes)
end = random.choice(nodes)

path = compute_route(start, end)

print("Start:", start)
print("End:", end)
print("Path length:", len(path))

# 🔽 SAVE ROUTE
with open("../data/last_route.pkl", "wb") as f:
    pickle.dump(path, f)
