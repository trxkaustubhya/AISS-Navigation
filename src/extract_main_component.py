# # src/extract_main_component.py

# import pickle
# import networkx as nx

# IN_FILE  = "data/nav_graph_texas.gpickle"

# # ✅ NEW OUTPUT (do not overwrite old)
# OUT_FILE = "data/nav_graph_texas_main_v2.gpickle"

# print("Loading graph...")
# G = pickle.load(open(IN_FILE, "rb"))

# print("Nodes:", G.number_of_nodes())
# print("Edges:", G.number_of_edges())

# print("\nFinding largest connected component...")
# largest = max(nx.connected_components(G), key=len)

# print("Main component nodes:", len(largest))

# G_main = G.subgraph(largest).copy()

# print("\nSaving cleaned routing graph...")
# pickle.dump(G_main, open(OUT_FILE, "wb"))

# print("✅ Saved:", OUT_FILE)
# print("Final nodes:", G_main.number_of_nodes())
# print("Final edges:", G_main.number_of_edges())

# extract_main_component.py

import pickle
import networkx as nx
from pathlib import Path

DATA_DIR = Path("data")

with open(DATA_DIR / "nav_graph_texas.gpickle", "rb") as f:
    G = pickle.load(f)

print("Original nodes:", G.number_of_nodes())

components = list(nx.connected_components(G))
components.sort(key=len, reverse=True)

main_nodes = components[0]

print("Main component size:", len(main_nodes))

G_main = G.subgraph(main_nodes).copy()

with open(DATA_DIR / "nav_graph_texas_main_v3.gpickle", "wb") as f:
    pickle.dump(G_main, f)

print("Saved nav_graph_texas_main_v3.gpickle")